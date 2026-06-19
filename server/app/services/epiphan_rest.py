from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import httpx

from ..config import Settings

LOGGER = logging.getLogger(__name__)
VALID_EVENT_COMMANDS = {"start", "stop", "pause", "resume"}


@dataclass(frozen=True)
class EpiphanControlResult:
    ok: bool
    message: str
    effective_action: str | None = None
    error: str | None = None


class EpiphanRestService:
    """Controls CMS/Panopto events through the Pearl REST API v2.0."""

    def __init__(self, settings: Settings, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.settings = settings
        self.transport = transport

    def _api_base(self, epiphan_ip: str) -> str:
        if epiphan_ip.startswith(("http://", "https://")):
            base = epiphan_ip.rstrip("/")
            if base.endswith("/api/v2.0"):
                return base
            return base + "/api/v2.0"
        scheme = "https" if self.settings.epiphan_use_https else "http"
        return f"{scheme}://{epiphan_ip.rstrip('/')}/api/v2.0"

    async def _request(
        self,
        epiphan_ip: str,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{self._api_base(epiphan_ip)}{path}"
        async with httpx.AsyncClient(
            auth=(self.settings.epiphan_username, self.settings.epiphan_password_value),
            timeout=self.settings.epiphan_timeout_seconds,
            verify=self.settings.epiphan_verify_tls,
            transport=self.transport,
        ) as client:
            response = await client.request(method, url, params=params, json=json)

        try:
            payload = response.json()
        except ValueError as exc:
            raise RuntimeError(f"Epiphan returned non-JSON response: HTTP {response.status_code}") from exc
        if not isinstance(payload, dict):
            raise RuntimeError(f"Epiphan returned unexpected JSON response: HTTP {response.status_code}")

        if response.status_code >= 400:
            message = payload.get("message")
            raise RuntimeError(message or f"Epiphan returned HTTP {response.status_code}")

        status = str(payload.get("status", "")).lower()
        if status not in {"ok"}:
            message = payload.get("message") or f"Epiphan returned status {status or 'unknown'}"
            raise RuntimeError(message)

        return payload

    async def list_events(
        self,
        epiphan_ip: str,
        *,
        status: str | None = None,
        from_ts: int | None = None,
        to_ts: int | None = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": self.settings.event_query_limit}
        if status is not None:
            params["status"] = status
        if from_ts is not None:
            params["from"] = _unix_timestamp_to_api_datetime(from_ts)
        if to_ts is not None:
            params["to"] = _unix_timestamp_to_api_datetime(to_ts)

        payload = await self._request(
            epiphan_ip,
            "GET",
            "/schedule/events",
            params=params,
        )
        result = payload.get("result", [])
        if not isinstance(result, list):
            raise RuntimeError("Epiphan event list response was not a list")
        return [event for event in result if isinstance(event, dict)]

    async def control_event(self, epiphan_ip: str, event_id: str, command: str) -> None:
        if command not in VALID_EVENT_COMMANDS:
            raise ValueError(f"Unsupported Epiphan event command: {command}")
        await self._request(epiphan_ip, "POST", f"/schedule/events/{event_id}/control/{command}")

    def _select_active_event(self, events: list[dict[str, Any]], wanted: tuple[str, ...]) -> dict[str, Any] | None:
        candidates: list[dict[str, Any]] = []
        for event in events:
            status = str(event.get("status", "")).lower()
            if status not in wanted:
                continue
            candidates.append(event)

        return sorted(candidates, key=_event_start_or_zero, reverse=True)[0] if candidates else None

    def _select_scheduled_event(self, events: list[dict[str, Any]], now: int) -> dict[str, Any] | None:
        candidates: list[dict[str, Any]] = []
        earliest_start = now - self.settings.event_start_grace_seconds
        latest_start = now + self.settings.event_lookahead_seconds
        for event in events:
            if str(event.get("status", "")).lower() != "scheduled":
                continue
            start = _event_start(event)
            if start is None or start < earliest_start or start > latest_start:
                continue
            candidates.append(event)

        return sorted(candidates, key=_event_start_or_zero)[0] if candidates else None

    async def trigger_f9(self, epiphan_ip: str) -> EpiphanControlResult:
        try:
            running = self._select_active_event(await self.list_events(epiphan_ip, status="running"), ("running",))
            if running:
                await self.control_event(epiphan_ip, _required_event_id(running), "pause")
                return EpiphanControlResult(True, "CMS event paused.", "paused")

            paused = self._select_active_event(await self.list_events(epiphan_ip, status="paused"), ("paused",))
            if paused:
                await self.control_event(epiphan_ip, _required_event_id(paused), "resume")
                return EpiphanControlResult(True, "CMS event resumed.", "resumed")

            now = int(time.time())
            scheduled = self._select_scheduled_event(
                await self.list_events(
                    epiphan_ip,
                    status="scheduled",
                    from_ts=now - self.settings.event_start_grace_seconds,
                    to_ts=now + self.settings.event_lookahead_seconds,
                ),
                now,
            )
            if scheduled:
                await self.control_event(epiphan_ip, _required_event_id(scheduled), "start")
                return EpiphanControlResult(True, "CMS event started early.", "started")

            return EpiphanControlResult(
                False,
                "No running, paused, or eligible scheduled CMS event was found.",
                error="no_active_event",
            )
        except Exception as exc:
            LOGGER.warning("Epiphan REST F9 trigger failed: %s", exc)
            return EpiphanControlResult(False, str(exc), error="epiphan_error")

    async def trigger_f10(self, epiphan_ip: str) -> EpiphanControlResult:
        try:
            active = self._select_active_event(await self.list_events(epiphan_ip, status="running"), ("running",))
            if active is None:
                active = self._select_active_event(await self.list_events(epiphan_ip, status="paused"), ("paused",))
            if not active:
                return EpiphanControlResult(
                    False,
                    "No running or paused CMS event was found to stop.",
                    error="no_active_event",
                )

            await self.control_event(epiphan_ip, _required_event_id(active), "stop")
            return EpiphanControlResult(True, "CMS event stopped.", "stopped")
        except Exception as exc:
            LOGGER.warning("Epiphan REST F10 trigger failed: %s", exc)
            return EpiphanControlResult(False, str(exc), error="epiphan_error")


def _event_start(event: dict[str, Any]) -> int | None:
    raw_start = event.get("start")
    if raw_start is None:
        return None
    if isinstance(raw_start, int):
        return raw_start
    if isinstance(raw_start, float):
        return int(raw_start)

    text = str(raw_start).strip()
    if not text:
        return None
    try:
        return int(float(text))
    except ValueError:
        pass

    iso_text = f"{text[:-1]}+00:00" if text.endswith("Z") else text
    try:
        parsed = datetime.fromisoformat(iso_text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return int(parsed.timestamp())


def _event_start_or_zero(event: dict[str, Any]) -> int:
    return _event_start(event) or 0


def _unix_timestamp_to_api_datetime(value: int) -> str:
    return datetime.fromtimestamp(value, tz=timezone.utc).isoformat().replace("+00:00", "Z")


def _required_event_id(event: dict[str, Any]) -> str:
    event_id = event.get("id")
    if event_id is None:
        raise RuntimeError("Selected Epiphan event did not include an id.")
    text = str(event_id).strip()
    if not text:
        raise RuntimeError("Selected Epiphan event included an empty id.")
    return text
