from __future__ import annotations

import asyncio
import logging
import re
import uuid
from collections.abc import Iterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import Settings, get_settings
from .db import initialise_database, make_engine, make_session_factory
from .models import RoomMapping, normalise_computer_name
from .schemas import TriggerAction, TriggerResponse
from .security import SecurityError, extract_client_identity, validate_identity_for_room
from .services.relay import RelayService

LOGGER = logging.getLogger("qub_epiphan_relay")
_CORRELATION_ID_RE = re.compile(r"^[A-Za-z0-9_.:-]{1,128}$")


class RoomActionLocks:
    """Serialises trigger requests per room inside a relay worker."""

    def __init__(self) -> None:
        self._guard = asyncio.Lock()
        self._locks: dict[str, asyncio.Lock] = {}

    async def for_room(self, room_key: str) -> asyncio.Lock:
        async with self._guard:
            lock = self._locks.get(room_key)
            if lock is None:
                lock = asyncio.Lock()
                self._locks[room_key] = lock
            return lock


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))

    engine = make_engine(settings)
    session_factory = make_session_factory(engine)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        initialise_database(engine)
        yield

    app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.session_factory = session_factory
    app.state.relay_service = RelayService(settings)
    app.state.room_action_locks = RoomActionLocks()

    def get_db() -> Iterator[Session]:
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/readyz", response_model=None)
    def readyz(db: Session = Depends(get_db)):
        db.execute(select(RoomMapping.id).limit(1))
        if not settings.epiphan_password_value:
            return JSONResponse({"status": "not_ready", "message": "EPIPHAN_PASSWORD is not configured."}, status_code=503)
        if settings.require_mtls and not settings.trusted_proxy_cidr_list:
            return JSONResponse(
                {"status": "not_ready", "message": "TRUSTED_PROXY_CIDRS is required when REQUIRE_MTLS is true."},
                status_code=503,
            )
        return {"status": "ok"}

    @app.post("/trigger", response_model=TriggerResponse)
    async def trigger(
        request: Request,
        computer_name: str = Query(min_length=1, max_length=128),
        action: TriggerAction = Query(),
        db: Session = Depends(get_db),
    ) -> JSONResponse:
        correlation_id = _correlation_id_from_request(request)
        mapped_name = normalise_computer_name(computer_name)

        try:
            identity = extract_client_identity(request, settings)
        except SecurityError as exc:
            return _failure(_status_for_error(exc.error), exc.error, exc.message, correlation_id)

        room = db.scalar(select(RoomMapping).where(RoomMapping.computer_name == mapped_name))
        if room is None:
            return _failure(404, "not_mapped", "No Epiphan mapping exists for this computer.", correlation_id)

        if not room.enabled:
            return _failure(403, "not_authorised", "This room mapping is disabled.", correlation_id)

        try:
            validate_identity_for_room(identity, room)
        except SecurityError as exc:
            return _failure(_status_for_error(exc.error), exc.error, exc.message, correlation_id)

        LOGGER.info("Trigger request %s action=%s computer=%s", correlation_id, action.value, mapped_name)
        room_lock = await app.state.room_action_locks.for_room(room.computer_name)
        async with room_lock:
            result = await app.state.relay_service.trigger(room, action)
        if result.ok:
            return JSONResponse(
                TriggerResponse(
                    ok=True,
                    effective_action=result.effective_action,
                    message=result.message,
                    correlation_id=correlation_id,
                ).model_dump(),
                status_code=200,
            )

        return _failure(_status_for_error(result.error), result.error or "epiphan_error", result.message, correlation_id)

    return app


def _correlation_id_from_request(request: Request) -> str:
    supplied = request.headers.get("X-Correlation-ID", "").strip()
    if supplied and _CORRELATION_ID_RE.fullmatch(supplied):
        return supplied
    return str(uuid.uuid4())


def _status_for_error(error: str | None) -> int:
    return {
        "no_active_event": 409,
        "epiphan_error": 502,
        "relay_misconfigured": 503,
        "not_authorised": 403,
        "not_mapped": 404,
    }.get(error or "", 500)


def _failure(status_code: int, error: str, message: str, correlation_id: str) -> JSONResponse:
    return JSONResponse(
        TriggerResponse(ok=False, error=error, message=message, correlation_id=correlation_id).model_dump(),
        status_code=status_code,
    )


app = create_app()
