from PySide6.QtCore import QEvent, Qt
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


def test_clipboard_history_does_not_show_clear_history_button(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    data = create_empty_data()
    data["clipboard_history"] = ["one", "two"]

    popup = PopupWindow(
        data,
        {"autostart_enabled": False, "clipboard_history_enabled": True},
        {
            "save": lambda: None,
            "copy_text": lambda text: None,
            "update_settings": lambda value: None,
        },
    )

    popup.show_clipboard_history()

    assert app is not None
    assert [popup.list_widget.item(index).text() for index in range(popup.list_widget.count())] == [
        "one",
        "two",
    ]
    assert [
        popup.list_widget.item(index).data(Qt.ItemDataRole.UserRole)["type"]
        for index in range(popup.list_widget.count())
    ] == ["history", "history"]


def test_popup_returns_to_root_when_shown_again(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    data = create_empty_data()
    folder = add_folder(data, "Работа")

    popup = PopupWindow(
        data,
        {"autostart_enabled": False, "clipboard_history_enabled": True},
        {
            "save": lambda: None,
            "copy_text": lambda text: None,
            "update_settings": lambda value: None,
        },
    )
    popup.handle_item_clicked(popup.list_widget.item(1))

    popup.show()
    app.processEvents()

    assert [
        popup.list_widget.item(index).data(Qt.ItemDataRole.UserRole)["type"]
        for index in range(popup.list_widget.count())
    ] == ["clipboard", "folder"]
    assert popup.list_widget.item(1).data(Qt.ItemDataRole.UserRole)["id"] == folder["id"]
    popup.hide()


def test_popup_list_does_not_use_horizontal_scrollbar(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    data = create_empty_data()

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
    assert popup.list_widget.horizontalScrollBarPolicy() == Qt.ScrollBarPolicy.ScrollBarAlwaysOff
    assert popup.list_widget.textElideMode() == Qt.TextElideMode.ElideRight


def test_untitled_multiline_snippet_is_displayed_as_single_line(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    data = create_empty_data()
    add_snippet(data, text="Первая строка\n\nВторая строка\tс табом")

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
    assert popup.list_widget.item(1).text() == "Первая строка Вторая строка с табом"


def test_popup_hides_when_window_deactivates(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    data = create_empty_data()

    popup = PopupWindow(
        data,
        {"autostart_enabled": False, "clipboard_history_enabled": True},
        {
            "save": lambda: None,
            "copy_text": lambda text: None,
            "update_settings": lambda value: None,
        },
    )
    popup.show()
    app.processEvents()

    QApplication.sendEvent(popup, QEvent(QEvent.Type.WindowDeactivate))

    assert app is not None
    assert not popup.isVisible()
