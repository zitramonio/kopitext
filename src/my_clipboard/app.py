from __future__ import annotations

import sys

from PySide6.QtGui import QClipboard
from PySide6.QtWidgets import QApplication

from my_clipboard import app_paths, autostart, settings_store, storage
from my_clipboard.clipboard_history import ClipboardHistoryService
from my_clipboard.domain import AppData
from my_clipboard.settings_store import Settings
from my_clipboard.tray import TrayController
from my_clipboard.ui.popup import PopupWindow, SettingsValue


class KopiTextApp:
    def __init__(self) -> None:
        self.qt_app = QApplication.instance() or QApplication(sys.argv)
        self.qt_app.setQuitOnLastWindowClosed(False)

        app_paths.migrate_legacy_app_data()
        self.data_path = app_paths.get_data_path()
        self.settings_path = app_paths.get_settings_path()
        self.data: AppData = storage.load_data(self.data_path)
        self.settings: Settings = settings_store.load_settings(self.settings_path)

        self.popup = PopupWindow(
            self.data,
            self.settings,
            {
                "save": self.save_data,
                "copy_text": self.copy_text,
                "update_settings": self.update_settings,
            },
        )
        self.clipboard_history = ClipboardHistoryService(
            self.qt_app.clipboard(),
            self.data,
            self.save_data,
            lambda: self.settings["clipboard_history_enabled"],
        )
        self.tray = TrayController(
            self.popup,
            self.quit,
            self.popup.open_settings,
        )

    def save_data(self) -> None:
        storage.save_data(self.data_path, self.data)

    def save_settings(self) -> None:
        settings_store.save_settings(self.settings_path, self.settings)

    def copy_text(self, text: str) -> None:
        self.qt_app.clipboard().setText(text, QClipboard.Mode.Clipboard)

    def update_settings(self, value: SettingsValue) -> None:
        self.settings.update(value)
        self.save_settings()
        autostart.set_autostart_enabled(self.settings["autostart_enabled"])

    def run(self) -> int:
        self.save_data()
        self.save_settings()
        self.tray.show()
        return self.qt_app.exec()

    def quit(self) -> None:
        self.save_data()
        self.save_settings()
        self.qt_app.quit()


def main() -> int:
    app = KopiTextApp()
    return app.run()
