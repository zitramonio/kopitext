from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from my_clipboard.domain import add_folder, add_snippet, create_empty_data
from my_clipboard.ui.popup import PopupWindow


def test_root_list_keeps_clipboard_first_and_folders_above_snippets(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    data = create_empty_data()
    first_folder = add_folder(data, "Работа")
    second_folder = add_folder(data, "Личное")
    add_snippet(data, text="Фраза без папки", title="Быстрая фраза")
    add_snippet(data, text="Фраза в папке", folder_id=first_folder["id"])

    popup = PopupWindow(
        data,
        {"autostart_enabled": False, "clipboard_history_enabled": True},
        {
            "save": lambda: None,
            "copy_text": lambda text: None,
            "update_settings": lambda value: None,
        },
    )

    assert app is not None
    assert [
        popup.list_widget.item(index).data(Qt.ItemDataRole.UserRole)["type"]
        for index in range(popup.list_widget.count())
    ] == ["clipboard", "folder", "folder", "snippet"]
    assert [
        popup.list_widget.item(index).text()
        for index in range(popup.list_widget.count())
    ] == ["Буфер обмена", "Работа", "Личное", "Быстрая фраза"]
    assert popup.list_widget.item(1).data(Qt.ItemDataRole.UserRole)["id"] == first_folder["id"]
    assert popup.list_widget.item(2).data(Qt.ItemDataRole.UserRole)["id"] == second_folder["id"]
    assert not popup.list_widget.item(1).icon().isNull()
