from __future__ import annotations

import re
from dataclasses import dataclass

import httpx

from ..config import Settings


@dataclass(frozen=True)
class LegacyControlResult:
    ok: bool
    message: str
    effective_action: str | None = None
    error: str | None = None


class EpiphanLegacyService:
    """Scaffold for documented Pearl Legacy HTTP/HTTPS recorder commands."""

    def __init__(self, settings: Settings, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.settings = settings
        self.transport = transport

    def _base_url(self, epiphan_ip: str) -> str:
        if epiphan_ip.startswith(("http://", "https://")):
            return epiphan_ip.rstrip("/")
        scheme = "https" if self.settings.epiphan_use_https else "http"
        return f"{scheme}://{epiphan_ip.rstrip('/')}"

    async def _set_rec_enabled(self, epiphan_ip: str, recorder_id: str, value: str) -> None:
        recorder_id = _validated_recorder_id(recorder_id)
        url = f"{self._base_url(epiphan_ip)}/admin/channelm{recorder_id}/set_params.cgi"
        async with httpx.AsyncClient(
            auth=(self.settings.epiphan_username, self.settings.epiphan_password_value),
            timeout=self.settings.epiphan_timeout_seconds,
            verify=self.settings.epiphan_verify_tls,
            transport=self.transport,
        ) as client:
            response = await client.get(url, params={"rec_enabled": value})
        response.raise_for_status()

    async def trigger_f9(self, epiphan_ip: str, recorder_id: str) -> LegacyControlResult:
        try:
            await self._set_rec_enabled(epiphan_ip, recorder_id, "on")
            return LegacyControlResult(True, "Legacy recorder start command sent.", "started")
        except Exception as exc:
            return LegacyControlResult(False, str(exc), error="epiphan_error")

    async def trigger_f10(self, epiphan_ip: str, recorder_id: str) -> LegacyControlResult:
        try:
            await self._set_rec_enabled(epiphan_ip, recorder_id, "")
            return LegacyControlResult(True, "Legacy recorder stop command sent.", "stopped")
        except Exception as exc:
            return LegacyControlResult(False, str(exc), error="epiphan_error")


def _validated_recorder_id(recorder_id: str) -> str:
    text = str(recorder_id).strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", text):
        raise ValueError("Epiphan recorder ID must be 1-64 letters, numbers, underscores, or hyphens.")
    return text
