from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QColor, QFont, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QWidget

TRAY_ICON_FILENAME = "tray_icon_variant3.ico"


def tray_icon_path() -> Path:
    frozen_root = getattr(sys, "_MEIPASS", None)
    if frozen_root:
        frozen_path = Path(frozen_root) / "my_clipboard" / "assets" / TRAY_ICON_FILENAME
        if frozen_path.exists():
            return frozen_path

    return Path(__file__).resolve().parent / "assets" / TRAY_ICON_FILENAME


def create_tray_icon() -> QIcon:
    icon = QIcon(str(tray_icon_path()))
    if not icon.isNull():
        return icon

    return create_default_icon()


def create_default_icon() -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill(QColor("#2563eb"))

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.GlobalColor.white)
    font = QFont()
    font.setBold(True)
    font.setPixelSize(30)
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "MC")
    painter.end()

    return QIcon(pixmap)


class TrayController:
    def __init__(
        self,
        popup: QWidget,
        quit_callback: Callable[[], None],
        settings_callback: Callable[[], None],
    ) -> None:
        self._popup = popup
        self._quit_callback = quit_callback
        self._settings_callback = settings_callback

        self._tray = QSystemTrayIcon(create_tray_icon())
        self._menu = self._create_menu()
        self._tray.setToolTip("My Clipboard")
        self._tray.setContextMenu(self._menu)
        self._tray.activated.connect(self._handle_activated)

    def show(self) -> None:
        self._tray.show()

    def toggle_popup(self) -> None:
        if self._popup.isVisible():
            self._popup.hide()
            return

        self._position_popup()
        self._popup.show()
        self._popup.raise_()
        self._popup.activateWindow()

    def _create_menu(self) -> QMenu:
        menu = QMenu()

        open_action = QAction("Открыть", menu)
        open_action.triggered.connect(self.toggle_popup)
        settings_action = QAction("Настройки", menu)
        settings_action.triggered.connect(self._settings_callback)
        quit_action = QAction("Выход", menu)
        quit_action.triggered.connect(self._quit_callback)

        menu.addAction(open_action)
        menu.addAction(settings_action)
        menu.addSeparator()
        menu.addAction(quit_action)
        return menu

    def _handle_activated(
        self, reason: QSystemTrayIcon.ActivationReason
    ) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.toggle_popup()

    def _position_popup(self) -> None:
        screen = QApplication.primaryScreen()
        if screen is None:
            return

        margin = 12
        geometry = screen.availableGeometry()
        x = geometry.right() - self._popup.width() - margin
        y = geometry.bottom() - self._popup.height() - margin
        self._popup.move(max(geometry.left(), x), max(geometry.top(), y))
