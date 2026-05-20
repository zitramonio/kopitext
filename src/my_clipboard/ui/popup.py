from __future__ import annotations

from collections.abc import Callable
from typing import TypedDict

from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QPushButton,
    QStyle,
    QVBoxLayout,
    QWidget,
)

from my_clipboard.domain import (
    AppData,
    add_folder,
    add_snippet,
    delete_folder,
    delete_snippet,
    display_text_for_snippet,
    find_folder,
    find_snippet,
    snippets_for_folder,
    update_folder,
    update_snippet,
)
from my_clipboard.ui.dialogs import FolderDialog, SettingsDialog, SnippetDialog
from my_clipboard.ui.style import APP_STYLE


class SettingsValue(TypedDict):
    autostart_enabled: bool
    clipboard_history_enabled: bool


class PopupCallbacks(TypedDict):
    save: Callable[[], None]
    copy_text: Callable[[str], None]
    update_settings: Callable[[SettingsValue], None]


class ItemPayload(TypedDict, total=False):
    type: str
    id: str
    text: str


class PopupWindow(QWidget):
    def __init__(
        self,
        data: AppData,
        settings: SettingsValue,
        callbacks: PopupCallbacks,
    ) -> None:
        super().__init__(None, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        self._data = data
        self._settings = settings
        self._callbacks = callbacks
        self._current_folder_id: str | None = None
        self._showing_history = False
        self._folder_icon = self.style().standardIcon(
            QStyle.StandardPixmap.SP_DirIcon
        )

        self.setObjectName("popup")
        self.setFixedSize(360, 460)
        self.setStyleSheet(APP_STYLE)

        self.back_button = QPushButton("Назад")
        self.back_button.clicked.connect(self.show_root)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск")
        self.search.textChanged.connect(self.refresh)

        self.add_button = QPushButton("+")
        self.add_button.setFixedWidth(34)
        self.add_button.clicked.connect(self.open_add_menu)

        self.settings_button = QPushButton("...")
        self.settings_button.setFixedWidth(38)
        self.settings_button.clicked.connect(self.open_settings)

        top_layout = QHBoxLayout()
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_layout.addWidget(self.back_button)
        top_layout.addWidget(self.search, 1)
        top_layout.addWidget(self.add_button)
        top_layout.addWidget(self.settings_button)

        self.list_widget = QListWidget()
        self.list_widget.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.list_widget.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.list_widget.itemClicked.connect(self.handle_item_clicked)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        layout.addLayout(top_layout)
        layout.addWidget(self.list_widget, 1)

        self.refresh()

    def focusOutEvent(self, event) -> None:
        self.hide()
        super().focusOutEvent(event)

    def showEvent(self, event) -> None:
        self.show_root()
        super().showEvent(event)

    def event(self, event) -> bool:
        if event.type() == QEvent.Type.WindowDeactivate:
            if (
                QApplication.activePopupWidget() is None
                and QApplication.activeModalWidget() is None
            ):
                self.hide()

        return super().event(event)

    def show_root(self) -> None:
        self._current_folder_id = None
        self._showing_history = False
        self.refresh()

    def show_clipboard_history(self) -> None:
        self._current_folder_id = None
        self._showing_history = True
        self.refresh()

    def refresh(self) -> None:
        query = self.search.text().casefold().strip()
        self.list_widget.clear()
        self.back_button.setVisible(
            self._current_folder_id is not None or self._showing_history
        )

        if self._current_folder_id is not None:
            folder = find_folder(self._data, self._current_folder_id)
            if folder is None:
                self._current_folder_id = None

        if self._showing_history:
            for text in self._data["clipboard_history"]:
                self._add_item(text, {"type": "history", "text": text}, query)
            return

        if self._current_folder_id is None:
            self._add_item(
                "Буфер обмена",
                {"type": "clipboard"},
                "",
            )
            for folder in self._data["folders"]:
                self._add_item(
                    folder["name"],
                    {"type": "folder", "id": folder["id"]},
                    query,
                    self._folder_icon,
                )
            snippets = snippets_for_folder(self._data, None)
        else:
            snippets = snippets_for_folder(self._data, self._current_folder_id)

        for snippet in snippets:
            self._add_item(
                display_text_for_snippet(snippet),
                {"type": "snippet", "id": snippet["id"]},
                query,
            )

    def _add_item(
        self,
        text: str,
        payload: ItemPayload,
        query: str,
        icon: QIcon | None = None,
    ) -> None:
        display_text = _single_line_text(text)
        if query and query not in display_text.casefold():
            return

        item = QListWidgetItem(display_text)
        if icon is not None:
            item.setIcon(icon)
        item.setData(Qt.ItemDataRole.UserRole, payload)
        self.list_widget.addItem(item)

    def handle_item_clicked(self, item: QListWidgetItem) -> None:
        payload = item.data(Qt.ItemDataRole.UserRole)
        item_type = payload["type"]

        if item_type == "folder":
            folder_id = payload["id"]
            if find_folder(self._data, folder_id) is None:
                self.refresh()
                return
            self._current_folder_id = folder_id
            self._showing_history = False
            self.refresh()
            return

        if item_type == "clipboard":
            self.show_clipboard_history()
            return

        if item_type == "snippet":
            snippet = find_snippet(self._data, payload["id"])
            if snippet is None:
                self.refresh()
                return
            self._callbacks["copy_text"](snippet["text"])
            self.hide()
            return

        if item_type == "history":
            self._callbacks["copy_text"](payload["text"])
            self.hide()
            return

    def contextMenuEvent(self, event) -> None:
        item = self.list_widget.itemAt(self.list_widget.mapFromGlobal(event.globalPos()))
        if item is None:
            return

        payload = item.data(Qt.ItemDataRole.UserRole)
        if payload["type"] not in {"folder", "snippet"}:
            return

        menu = QMenu(self)
        edit_action = QAction("Редактировать", self)
        delete_action = QAction("Удалить", self)
        menu.addAction(edit_action)
        menu.addAction(delete_action)

        action = menu.exec(event.globalPos())
        if action == edit_action:
            self.edit_item(payload)
        elif action == delete_action:
            self.delete_item(payload)

    def open_add_menu(self) -> None:
        menu = QMenu(self)
        folder_action = QAction("Папка", self)
        snippet_action = QAction("Фраза", self)
        menu.addAction(folder_action)
        menu.addAction(snippet_action)

        action = menu.exec(self.add_button.mapToGlobal(self.add_button.rect().bottomLeft()))
        if action == folder_action:
            self.add_folder()
        elif action == snippet_action:
            self.add_snippet()

    def add_folder(self) -> None:
        dialog = FolderDialog(self)
        if dialog.exec():
            add_folder(self._data, dialog.value())
            self._callbacks["save"]()
            self.refresh()

    def add_snippet(self) -> None:
        folder_id = self._current_folder_id
        if folder_id is not None and find_folder(self._data, folder_id) is None:
            folder_id = None

        dialog = SnippetDialog(
            self,
            folders=self._data["folders"],
            folder_id=folder_id,
        )
        if dialog.exec():
            value = dialog.value()
            add_snippet(
                self._data,
                text=value["text"] or "",
                title=value["title"] or "",
                folder_id=value["folder_id"],
            )
            self._callbacks["save"]()
            self.refresh()

    def edit_item(self, payload: ItemPayload) -> None:
        if payload["type"] == "folder":
            folder = find_folder(self._data, payload["id"])
            if folder is None:
                self.refresh()
                return

            dialog = FolderDialog(self, name=folder["name"])
            if dialog.exec():
                if update_folder(self._data, folder["id"], dialog.value()) is not None:
                    self._callbacks["save"]()
                self.refresh()
            return

        if payload["type"] == "snippet":
            snippet = find_snippet(self._data, payload["id"])
            if snippet is None:
                self.refresh()
                return

            dialog = SnippetDialog(
                self,
                folders=self._data["folders"],
                title=snippet["title"],
                text=snippet["text"],
                folder_id=snippet["folder_id"],
            )
            if dialog.exec():
                value = dialog.value()
                if (
                    update_snippet(
                        self._data,
                        snippet["id"],
                        text=value["text"] or "",
                        title=value["title"] or "",
                        folder_id=value["folder_id"],
                    )
                    is not None
                ):
                    self._callbacks["save"]()
                self.refresh()

    def delete_item(self, payload: ItemPayload) -> None:
        if payload["type"] == "folder":
            answer = QMessageBox.question(
                self,
                "Удалить папку",
                "Удалить папку и все фразы внутри?",
            )
            if answer == QMessageBox.StandardButton.Yes:
                if delete_folder(self._data, payload["id"]) is not None:
                    self._callbacks["save"]()
                self.show_root()
            return

        if payload["type"] == "snippet":
            if delete_snippet(self._data, payload["id"]) is not None:
                self._callbacks["save"]()
            self.refresh()

    def open_settings(self) -> None:
        dialog = SettingsDialog(
            self,
            autostart_enabled=self._settings["autostart_enabled"],
            clipboard_history_enabled=self._settings["clipboard_history_enabled"],
        )
        if dialog.exec():
            value = dialog.value()
            self._settings.update(value)
            self._callbacks["update_settings"](value)


def _single_line_text(text: str) -> str:
    return " ".join(text.split())
