from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QObject, QPropertyAnimation, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from .relay_client import TriggerResult

QUB_BLUE = "#002452"
QUB_RED = "#b90e31"
QUB_GOLD = "#fabd0f"
WHITE = "#ffffff"


class ToastWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(360, 112)

        self.frame = QFrame(self)
        self.frame.setObjectName("toastFrame")
        self.frame.setStyleSheet(
            f"""
            QFrame#toastFrame {{
                background-color: {QUB_BLUE};
                border: 3px solid {QUB_RED};
                border-radius: 8px;
            }}
            QLabel {{
                color: {WHITE};
                background: transparent;
            }}
            """
        )

        self.title = QLabel("Epiphan")
        title_font = QFont("Segoe UI", 13)
        title_font.setBold(True)
        self.title.setFont(title_font)

        self.message = QLabel("")
        self.message.setWordWrap(True)
        self.message.setFont(QFont("Segoe UI", 10))

        accent = QFrame()
        accent.setFixedWidth(8)
        accent.setStyleSheet(f"background-color: {QUB_GOLD}; border-radius: 3px;")

        text_layout = QVBoxLayout()
        text_layout.setContentsMargins(12, 10, 12, 10)
        text_layout.addWidget(self.title)
        text_layout.addWidget(self.message)

        layout = QHBoxLayout(self.frame)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.addWidget(accent)
        layout.addLayout(text_layout)

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(self.frame)

        self._fade = QPropertyAnimation(self, b"windowOpacity")
        self._fade.setDuration(650)
        self._fade.setStartValue(1.0)
        self._fade.setEndValue(0.0)
        self._fade.setEasingCurve(QEasingCurve.Type.OutQuad)
        self._fade.finished.connect(self.hide)

    def show_message(self, title: str, message: str, error: bool = False) -> None:
        self.title.setText(title)
        self.message.setText(message)
        border = QUB_RED if error else QUB_GOLD
        self.frame.setStyleSheet(
            f"""
            QFrame#toastFrame {{
                background-color: {QUB_BLUE};
                border: 3px solid {border};
                border-radius: 8px;
            }}
            QLabel {{
                color: {WHITE};
                background: transparent;
            }}
            """
        )

        screen = QApplication.primaryScreen()
        if screen is not None:
            area = screen.availableGeometry()
            self.move(area.right() - self.width() - 24, area.bottom() - self.height() - 24)

        self._fade.stop()
        self.setWindowOpacity(1.0)
        self.show()
        QTimer.singleShot(3000, self._fade.start)


class ToastManager(QObject):
    show_signal = pyqtSignal(str, str, bool)

    def __init__(self) -> None:
        super().__init__()
        self.window = ToastWindow()
        self.show_signal.connect(self.window.show_message)

    def show_result(self, result: TriggerResult) -> None:
        title, message, is_error = toast_text_for_result(result)
        self.show_signal.emit(title, message, is_error)


def toast_text_for_result(result: TriggerResult) -> tuple[str, str, bool]:
    if not result.ok:
        return ("Epiphan: Action Failed", result.message, True)
    if result.effective_action == "paused":
        return ("Epiphan: Recording Paused", result.message, False)
    if result.effective_action == "resumed":
        return ("Epiphan: Recording Resumed", result.message, False)
    if result.effective_action == "started":
        return ("Epiphan: Recording Started", result.message, False)
    if result.effective_action == "stopped":
        return ("Epiphan: Recording Stopped", result.message, False)
    return ("Epiphan: Action Complete", result.message, False)
