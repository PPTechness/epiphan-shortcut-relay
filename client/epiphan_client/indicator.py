from __future__ import annotations

import logging
import subprocess
import threading
import time
from dataclasses import dataclass

import requests

from .config import IndicatorConfig
from .relay_client import TriggerResult

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class LightState:
    name: str
    colour: tuple[int, int, int]
    hex_colour: str


LIGHT_STATES = {
    "recording": LightState("recording", (185, 14, 49), "#b90e31"),
    "paused": LightState("paused", (250, 189, 15), "#fabd0f"),
    "stopped": LightState("stopped", (96, 96, 96), "#606060"),
    "error": LightState("error", (0, 36, 82), "#002452"),
}


class IndicatorLight:
    """Optional Kuando/Panopto-style light state synchronisation."""

    def __init__(self, config: IndicatorConfig) -> None:
        self.config = config
        self._lock = threading.Lock()
        self._busylight = None
        self._busylight_failed = False

    def set_from_result(self, result: TriggerResult) -> None:
        if not self.config.enabled:
            return
        state = self._state_from_result(result)
        thread = threading.Thread(target=self.set_state, args=(state,), daemon=True)
        thread.start()

    def set_state(self, state_name: str) -> None:
        state = LIGHT_STATES.get(state_name, LIGHT_STATES["error"])
        with self._lock:
            try:
                self._set_state_locked(state)
            except Exception as exc:
                LOGGER.debug("Indicator light update failed: %s", exc)

    def _set_state_locked(self, state: LightState) -> None:
        driver = self.config.driver.lower()
        if driver in {"auto", "busylight_core"} and self._set_busylight_core(state):
            return
        if driver in {"auto", "http"} and self.config.http_url:
            self._set_http(state)
            return
        if driver in {"auto", "command"} and self.config.command:
            self._set_command(state)

    def _set_busylight_core(self, state: LightState) -> bool:
        if self._busylight_failed:
            return False
        if self._busylight is None:
            try:
                from busylight_core import Light

                self._busylight = Light.first_light()
            except Exception as exc:
                self._busylight_failed = True
                LOGGER.debug("No busylight_core-compatible light found: %s", exc)
                return False

        if self._busylight is None:
            self._busylight_failed = True
            return False

        if self.config.blink_on_change:
            for _ in range(2):
                self._busylight.on(state.colour)
                time.sleep(0.18)
                self._busylight.off()
                time.sleep(0.12)
        self._busylight.on(state.colour)
        return True

    def _set_http(self, state: LightState) -> None:
        requests.post(
            self.config.http_url,
            json={"state": state.name, "colour": state.hex_colour, "rgb": state.colour},
            timeout=1.5,
        ).raise_for_status()

    def _set_command(self, state: LightState) -> None:
        red, green, blue = state.colour
        replacements = {
            "state": state.name,
            "colour": state.hex_colour,
            "color": state.hex_colour,
            "red": str(red),
            "green": str(green),
            "blue": str(blue),
        }
        command = [part.format(**replacements) for part in self.config.command]
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        subprocess.run(command, timeout=2, check=False, creationflags=creation_flags)

    @staticmethod
    def _state_from_result(result: TriggerResult) -> str:
        if not result.ok:
            return "error"
        if result.effective_action == "paused":
            return "paused"
        if result.effective_action in {"started", "resumed"}:
            return "recording"
        if result.effective_action == "stopped":
            return "stopped"
        return "error"
