from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QObject
from PySide6.QtGui import QClipboard

from my_clipboard.domain import AppData, record_clipboard_text


class ClipboardHistoryService(QObject):
    def __init__(
        self,
        clipboard: QClipboard,
        data: AppData,
        save_callback: Callable[[], None],
        is_enabled: Callable[[], bool],
    ) -> None:
        super().__init__()
        self._clipboard = clipboard
        self._data = data
        self._save_callback = save_callback
        self._is_enabled = is_enabled
        self._clipboard.dataChanged.connect(self._handle_data_changed)

    def _handle_data_changed(self) -> None:
        if not self._is_enabled():
            return

        text = self._clipboard.text(mode=QClipboard.Mode.Clipboard)
        changed = record_clipboard_text(self._data, text)
        if changed:
            self._save_callback()
