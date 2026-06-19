from __future__ import annotations

from collections.abc import Callable

import pystray
from PIL import Image, ImageDraw


class TrayApp:
    def __init__(self, on_exit: Callable[[], None]) -> None:
        self.on_exit = on_exit
        self.icon = pystray.Icon(
            "QUB Epiphan Shortcuts",
            icon=_build_icon(),
            title="QUB Epiphan Shortcuts",
            menu=pystray.Menu(
                pystray.MenuItem("QUB Epiphan Shortcuts", None, enabled=False),
                pystray.MenuItem("Exit", self._exit),
            ),
        )

    def start(self) -> None:
        self.icon.run_detached()

    def stop(self) -> None:
        self.icon.stop()

    def _exit(self, _icon, _item) -> None:
        self.on_exit()


def _build_icon() -> Image.Image:
    image = Image.new("RGBA", (64, 64), "#002452")
    draw = ImageDraw.Draw(image)
    draw.rectangle((4, 4, 59, 59), outline="#b90e31", width=5)
    draw.rectangle((12, 12, 51, 51), outline="#fabd0f", width=3)
    draw.text((24, 20), "E", fill="#ffffff")
    return image
