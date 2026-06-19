from __future__ import annotations

from dataclasses import dataclass

from ..config import Settings
from ..models import ControlMode, RoomMapping
from ..schemas import TriggerAction
from .epiphan_legacy import EpiphanLegacyService
from .epiphan_rest import EpiphanRestService


@dataclass(frozen=True)
class RelayResult:
    ok: bool
    message: str
    effective_action: str | None = None
    error: str | None = None


class RelayService:
    def __init__(
        self,
        settings: Settings,
        rest_service: EpiphanRestService | None = None,
        legacy_service: EpiphanLegacyService | None = None,
    ) -> None:
        self.settings = settings
        self.rest_service = rest_service or EpiphanRestService(settings)
        self.legacy_service = legacy_service or EpiphanLegacyService(settings)

    async def trigger(self, room: RoomMapping, action: TriggerAction) -> RelayResult:
        if room.control_mode == ControlMode.LEGACY:
            return await self._trigger_legacy(room, action)

        rest_result = await self._trigger_rest(room, action)
        if rest_result.ok or room.control_mode == ControlMode.CMS:
            return rest_result

        if rest_result.error == "no_active_event" and room.control_mode == ControlMode.CMS_FIRST:
            return await self._trigger_legacy(room, action)

        return rest_result

    async def _trigger_rest(self, room: RoomMapping, action: TriggerAction) -> RelayResult:
        if action == TriggerAction.F9:
            result = await self.rest_service.trigger_f9(room.epiphan_ip)
        else:
            result = await self.rest_service.trigger_f10(room.epiphan_ip)
        return RelayResult(result.ok, result.message, result.effective_action, result.error)

    async def _trigger_legacy(self, room: RoomMapping, action: TriggerAction) -> RelayResult:
        if action == TriggerAction.F9:
            result = await self.legacy_service.trigger_f9(room.epiphan_ip, room.epiphan_recorder_id)
        else:
            result = await self.legacy_service.trigger_f10(room.epiphan_ip, room.epiphan_recorder_id)
        return RelayResult(result.ok, result.message, result.effective_action, result.error)
