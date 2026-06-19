from __future__ import annotations

import time
from datetime import datetime, timezone

import httpx
import pytest

from server.app.config import Settings
from server.app.services.epiphan_rest import EpiphanRestService


def make_settings() -> Settings:
    return Settings(epiphan_username="operator", epiphan_password="secret", require_mtls=False)


@pytest.mark.asyncio
async def test_f9_pauses_running_event() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path.endswith("/schedule/events"):
            return httpx.Response(200, json={"status": "ok", "result": [{"id": "evt1", "status": "running", "start": 100}]})
        return httpx.Response(200, json={"status": "ok"})

    service = EpiphanRestService(make_settings(), transport=httpx.MockTransport(handler))
    result = await service.trigger_f9("10.0.0.10")

    assert result.ok is True
    assert result.effective_action == "paused"
    assert requests[0].url.params["status"] == "running"
    assert requests[-1].url.path == "/api/v2.0/schedule/events/evt1/control/pause"


@pytest.mark.asyncio
async def test_f9_resumes_paused_event() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/schedule/events"):
            return httpx.Response(200, json={"status": "ok", "result": [{"id": "evt2", "status": "paused", "start": 100}]})
        return httpx.Response(200, json={"status": "ok"})

    service = EpiphanRestService(make_settings(), transport=httpx.MockTransport(handler))
    result = await service.trigger_f9("10.0.0.10")

    assert result.ok is True
    assert result.effective_action == "resumed"


@pytest.mark.asyncio
async def test_f10_stops_active_event() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path.endswith("/schedule/events"):
            return httpx.Response(200, json={"status": "ok", "result": [{"id": "evt3", "status": "paused", "start": 100}]})
        return httpx.Response(200, json={"status": "ok"})

    service = EpiphanRestService(make_settings(), transport=httpx.MockTransport(handler))
    result = await service.trigger_f10("10.0.0.10")

    assert result.ok is True
    assert result.effective_action == "stopped"
    assert requests[-1].url.path == "/api/v2.0/schedule/events/evt3/control/stop"


@pytest.mark.asyncio
async def test_f9_starts_earliest_eligible_scheduled_event() -> None:
    now = int(time.time())
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path.endswith("/schedule/events"):
            status = request.url.params.get("status")
            if status in {"running", "paused"}:
                return httpx.Response(200, json={"status": "ok", "result": []})
            return httpx.Response(
                200,
                json={
                    "status": "ok",
                    "result": [
                        {"id": "evt_later", "status": "scheduled", "start": now + 900},
                        {"id": "evt_soon", "status": "scheduled", "start": now + 120},
                    ],
                },
            )
        return httpx.Response(200, json={"status": "ok"})

    service = EpiphanRestService(make_settings(), transport=httpx.MockTransport(handler))
    result = await service.trigger_f9("10.0.0.10")

    assert result.ok is True
    assert result.effective_action == "started"
    assert requests[-1].url.path == "/api/v2.0/schedule/events/evt_soon/control/start"
    assert requests[-2].url.params["status"] == "scheduled"
    assert "from" in requests[-2].url.params
    assert "to" in requests[-2].url.params


@pytest.mark.asyncio
async def test_f9_selects_scheduled_event_with_iso_start_time() -> None:
    now = int(time.time())
    iso_start = datetime.fromtimestamp(now + 120, tz=timezone.utc).isoformat().replace("+00:00", "Z")

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/schedule/events"):
            status = request.url.params.get("status")
            if status in {"running", "paused"}:
                return httpx.Response(200, json={"status": "ok", "result": []})
            return httpx.Response(
                200,
                json={"status": "ok", "result": [{"id": "evt_iso", "status": "scheduled", "start": iso_start}]},
            )
        return httpx.Response(200, json={"status": "ok"})

    service = EpiphanRestService(make_settings(), transport=httpx.MockTransport(handler))
    result = await service.trigger_f9("10.0.0.10")

    assert result.ok is True
    assert result.effective_action == "started"


@pytest.mark.asyncio
async def test_f9_can_start_recently_due_scheduled_event() -> None:
    now = int(time.time())

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/schedule/events"):
            status = request.url.params.get("status")
            if status in {"running", "paused"}:
                return httpx.Response(200, json={"status": "ok", "result": []})
            return httpx.Response(
                200,
                json={"status": "ok", "result": [{"id": "evt_due", "status": "scheduled", "start": now - 60}]},
            )
        return httpx.Response(200, json={"status": "ok"})

    service = EpiphanRestService(make_settings(), transport=httpx.MockTransport(handler))
    result = await service.trigger_f9("10.0.0.10")

    assert result.ok is True
    assert result.effective_action == "started"


@pytest.mark.asyncio
async def test_epiphan_busy_maps_to_failure() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"status": "busy", "message": "try later"})

    service = EpiphanRestService(make_settings(), transport=httpx.MockTransport(handler))
    result = await service.trigger_f9("10.0.0.10")

    assert result.ok is False
    assert result.error == "epiphan_error"
    assert "try later" in result.message


@pytest.mark.asyncio
async def test_unexpected_epiphan_json_shape_maps_to_failure() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=["not", "an", "object"])

    service = EpiphanRestService(make_settings(), transport=httpx.MockTransport(handler))
    result = await service.trigger_f9("10.0.0.10")

    assert result.ok is False
    assert result.error == "epiphan_error"
    assert "unexpected JSON response" in result.message
