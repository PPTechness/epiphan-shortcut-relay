from __future__ import annotations

import logging
import sys
import threading

from PyQt6.QtWidgets import QApplication

from .config import ClientConfig
from .hotkeys import HotkeyListener
from .indicator import IndicatorLight
from .relay_client import RelayClient, TriggerResult
from .toast import ToastManager
from .tray import TrayApp

LOGGER = logging.getLogger(__name__)


class ClientController:
    def __init__(self, relay: RelayClient, toast: ToastManager, indicator: IndicatorLight) -> None:
        self.relay = relay
        self.toast = toast
        self.indicator = indicator
        self._inflight_lock = threading.Lock()
        self._action_inflight = False

    def handle_hotkey(self, action: str) -> None:
        with self._inflight_lock:
            if self._action_inflight:
                self.toast.show_result(
                    TriggerResult(
                        False,
                        "Another recording shortcut action is still in progress. Wait for the result, then try again.",
                        error="action_in_progress",
                    )
                )
                return
            self._action_inflight = True

        thread = threading.Thread(target=self._trigger, args=(action,), daemon=True)
        thread.start()

    def _trigger(self, action: str) -> None:
        try:
            LOGGER.info("Sending %s trigger for %s", action, self.relay.computer_name)
            result = self.relay.trigger(action)
            self.indicator.set_from_result(result)
            self.toast.show_result(result)
        finally:
            with self._inflight_lock:
                self._action_inflight = False


def main() -> int:
    logging.basicConfig(level=logging.INFO)
    config = ClientConfig.load()

    qt_app = QApplication(sys.argv)
    qt_app.setQuitOnLastWindowClosed(False)

    toast = ToastManager()
    relay = RelayClient(config)
    indicator = IndicatorLight(config.indicator)
    controller = ClientController(relay, toast, indicator)
    hotkeys = HotkeyListener(controller.handle_hotkey, config.hotkey_debounce_ms)

    def quit_app() -> None:
        hotkeys.stop()
        tray.stop()
        qt_app.quit()

    tray = TrayApp(on_exit=quit_app)
    hotkeys.start()
    tray.start()

    return qt_app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
