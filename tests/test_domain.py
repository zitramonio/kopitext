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

    snippet = add_snippet(data, text="hello")

    with pytest.raises(ValueError, match="^Snippet text is required\\.$"):
        update_snippet(data, snippet["id"], text=" ", title="", folder_id=None)


def test_display_text_for_snippet_prefers_title_otherwise_text():
    titled = {"id": "1", "text": "body", "title": "Title", "folder_id": None}
    untitled = {"id": "2", "text": "body", "title": "", "folder_id": None}

    assert display_text_for_snippet(titled) == "Title"
    assert display_text_for_snippet(untitled) == "body"
