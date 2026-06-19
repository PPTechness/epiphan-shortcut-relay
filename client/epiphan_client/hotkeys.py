from __future__ import annotations

import logging
import time
from collections.abc import Callable

from pynput import keyboard

LOGGER = logging.getLogger(__name__)


class HotkeyListener:
    """Global F9/F10 listener with repeat-key debounce."""

    def __init__(self, callback: Callable[[str], None], debounce_ms: int = 750) -> None:
        self.callback = callback
        self.debounce_seconds = debounce_ms / 1000
        self._last_seen: dict[str, float] = {}
        self._listener: keyboard.Listener | None = None

    def start(self) -> None:
        if self._listener is not None:
            return
        self._listener = keyboard.Listener(on_press=self._on_press)
        self._listener.start()

    def stop(self) -> None:
        if self._listener is not None:
            self._listener.stop()
            self._listener = None

    def _on_press(self, key: keyboard.Key | keyboard.KeyCode | None) -> None:
        action: str | None = None
        if key == keyboard.Key.f9:
            action = "f9"
        elif key == keyboard.Key.f10:
            action = "f10"

        if action is None:
            return

        now = time.monotonic()
        if now - self._last_seen.get(action, 0) < self.debounce_seconds:
            return
        self._last_seen[action] = now
        try:
            self.callback(action)
        except Exception:
            LOGGER.exception("Hotkey callback failed for %s", action)
