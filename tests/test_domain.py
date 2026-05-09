import pytest

from my_clipboard.domain import (
    add_folder,
    add_snippet,
    create_empty_data,
    delete_folder,
    delete_snippet,
    display_text_for_snippet,
    find_folder,
    find_snippet,
    normalize_data,
    snippets_for_folder,
    update_folder,
    update_snippet,
)


def test_create_empty_data_returns_expected_shape():
    assert create_empty_data() == {
        "folders": [],
        "snippets": [],
        "clipboard_history": [],
    }


def test_normalize_data_keeps_only_clipboard_history_strings():
    data = normalize_data(
        {
            "folders": [],
            "snippets": [],
            "clipboard_history": ["one", {"bad": "shape"}, "two"],
        }
    )

    assert data["clipboard_history"] == ["one", "two"]


def test_add_update_delete_folder():
    data = create_empty_data()

    folder = add_folder(data, "Work")

    assert folder["id"]
    assert folder["name"] == "Work"
    assert data["folders"] == [folder]
    assert find_folder(data, folder["id"]) == folder

    updated = update_folder(data, folder["id"], "Personal")

    assert updated == {"id": folder["id"], "name": "Personal"}
    assert data["folders"] == [updated]

    deleted = delete_folder(data, folder["id"])

    assert deleted == updated
    assert data["folders"] == []
    assert find_folder(data, folder["id"]) is None


def test_folder_name_is_required():
    data = create_empty_data()

    with pytest.raises(ValueError, match="^Folder name is required\\.$"):
        add_folder(data, "")

    folder = add_folder(data, "Work")

    with pytest.raises(ValueError, match="^Folder name is required\\.$"):
        update_folder(data, folder["id"], " ")


def test_add_update_delete_snippet_without_folder():
    data = create_empty_data()

    snippet = add_snippet(data, text="hello", title="Greeting")

    assert snippet["id"]
    assert snippet["text"] == "hello"
    assert snippet["title"] == "Greeting"
    assert snippet["folder_id"] is None
    assert data["snippets"] == [snippet]
    assert find_snippet(data, snippet["id"]) == snippet
    assert snippets_for_folder(data, None) == [snippet]

    updated = update_snippet(
        data,
        snippet["id"],
        text="bye",
        title="Farewell",
        folder_id=None,
    )

    assert updated == {
        "id": snippet["id"],
        "text": "bye",
        "title": "Farewell",
        "folder_id": None,
    }
    assert data["snippets"] == [updated]

    deleted = delete_snippet(data, snippet["id"])

    assert deleted == updated
    assert data["snippets"] == []
    assert find_snippet(data, snippet["id"]) is None


def test_delete_folder_removes_its_snippets_but_keeps_unfiled_snippets():
    data = create_empty_data()
    folder = add_folder(data, "Work")
    filed = add_snippet(data, text="filed", folder_id=folder["id"])
    unfiled = add_snippet(data, text="unfiled")

    deleted = delete_folder(data, folder["id"])

    assert deleted == folder
    assert data["folders"] == []
    assert filed not in data["snippets"]
    assert data["snippets"] == [unfiled]


def test_snippet_text_is_required():
    data = create_empty_data()

    with pytest.raises(ValueError, match="^Snippet text is required\\.$"):
        add_snippet(data, text="")

    with pytest.raises(ValueError, match="^Snippet text is required\\.$"):
        add_snippet(data, text=" \n\t ")

    snippet = add_snippet(data, text="hello")

    with pytest.raises(ValueError, match="^Snippet text is required\\.$"):
        update_snippet(data, snippet["id"], text=" ", title="", folder_id=None)


def test_add_update_snippet_preserves_text_edges_and_trims_title():
    data = create_empty_data()

    snippet = add_snippet(data, text=" hello\n ", title=" Greeting ")

    assert snippet["text"] == " hello\n "
    assert snippet["title"] == "Greeting"

    updated = update_snippet(
        data,
        snippet["id"],
        text="\nbye \n",
        title=" Farewell ",
        folder_id=None,
    )

    assert updated is not None
    assert updated["text"] == "\nbye \n"
    assert updated["title"] == "Farewell"


def test_snippet_dialog_value_preserves_text_edges_and_trims_title(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    from my_clipboard.ui.dialogs import SnippetDialog

    app = QApplication.instance() or QApplication([])
    dialog = SnippetDialog(title=" Greeting ", text=" hello\n ")

    assert app is not None
    assert dialog.value()["title"] == "Greeting"
    assert dialog.value()["text"] == " hello\n "


def test_snippet_dialog_accept_rejects_whitespace_only_text(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication, QMessageBox

    from my_clipboard.ui.dialogs import SnippetDialog

    app = QApplication.instance() or QApplication([])
    dialog = SnippetDialog(text=" \n\t ")
    warnings: list[tuple[object, ...]] = []

    def fake_warning(*args: object) -> QMessageBox.StandardButton:
        warnings.append(args)
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    dialog.accept()

    assert app is not None
    assert warnings
    assert dialog.result() == 0


def test_display_text_for_snippet_prefers_title_otherwise_text():
    titled = {"id": "1", "text": "body", "title": "Title", "folder_id": None}
    untitled = {"id": "2", "text": "body", "title": "", "folder_id": None}

    assert display_text_for_snippet(titled) == "Title"
    assert display_text_for_snippet(untitled) == "body"
