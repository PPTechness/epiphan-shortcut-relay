from __future__ import annotations

from client.epiphan_client.config import IndicatorConfig
from client.epiphan_client.indicator import IndicatorLight, LIGHT_STATES
from client.epiphan_client.relay_client import TriggerResult


def test_indicator_maps_actions_to_qub_room_light_colours() -> None:
    assert LIGHT_STATES["recording"].hex_colour == "#b90e31"
    assert LIGHT_STATES["paused"].hex_colour == "#fabd0f"
    assert LIGHT_STATES["error"].hex_colour == "#002452"


def test_indicator_state_from_trigger_result() -> None:
    indicator = IndicatorLight(IndicatorConfig(enabled=False))

    assert indicator._state_from_result(TriggerResult(True, "Started", effective_action="started")) == "recording"
    assert indicator._state_from_result(TriggerResult(True, "Paused", effective_action="paused")) == "paused"
    assert indicator._state_from_result(TriggerResult(True, "Stopped", effective_action="stopped")) == "stopped"
    assert indicator._state_from_result(TriggerResult(False, "Failed", error="epiphan_error")) == "error"
