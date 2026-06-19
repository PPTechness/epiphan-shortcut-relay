from __future__ import annotations

import base64

import httpx
import pytest

from server.app.config import Settings
from server.app.services.epiphan_legacy import EpiphanLegacyService


@pytest.mark.asyncio
async def test_legacy_start_sends_documented_cgi_command() -> None:
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, text="OK")

    settings = Settings(epiphan_username="operator", epiphan_password="secret", require_mtls=False)
    service = EpiphanLegacyService(settings, transport=httpx.MockTransport(handler))
    result = await service.trigger_f9("10.0.0.10", "2")

    assert result.ok is True
    assert captured[0].url.path == "/admin/channelm2/set_params.cgi"
    assert captured[0].url.params["rec_enabled"] == "on"
    expected_auth = "Basic " + base64.b64encode(b"operator:secret").decode("ascii")
    assert captured[0].headers["authorization"] == expected_auth


@pytest.mark.asyncio
async def test_legacy_stop_sends_empty_rec_enabled() -> None:
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, text="OK")

    settings = Settings(epiphan_username="operator", epiphan_password="secret", require_mtls=False)
    service = EpiphanLegacyService(settings, transport=httpx.MockTransport(handler))
    result = await service.trigger_f10("10.0.0.10", "2")

    assert result.ok is True
    assert "rec_enabled=" in str(captured[0].url)


@pytest.mark.asyncio
async def test_legacy_rejects_unsafe_recorder_id() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        raise AssertionError("No request should be sent for an unsafe recorder id")

    settings = Settings(epiphan_username="operator", epiphan_password="secret", require_mtls=False)
    service = EpiphanLegacyService(settings, transport=httpx.MockTransport(handler))
    result = await service.trigger_f10("10.0.0.10", "../admin")

    assert result.ok is False
    assert result.error == "epiphan_error"
    assert "recorder ID" in result.message
