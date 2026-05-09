from __future__ import annotations

from typing import TypedDict, TypeGuard
from uuid import uuid4


class Folder(TypedDict):
    id: str
    name: str


class Snippet(TypedDict):
    id: str
    text: str
    title: str
    folder_id: str | None


class AppData(TypedDict):
    folders: list[Folder]
    snippets: list[Snippet]
    clipboard_history: list[str]


def create_empty_data() -> AppData:
    return {"folders": [], "snippets": [], "clipboard_history": []}


def normalize_data(raw: object) -> AppData:
    if not isinstance(raw, dict):
        return create_empty_data()

    data = create_empty_data()

    raw_folders = raw.get("folders", [])
    if isinstance(raw_folders, list):
        data["folders"] = [folder for folder in raw_folders if _is_folder(folder)]

    folder_ids = {folder["id"] for folder in data["folders"]}
    raw_snippets = raw.get("snippets", [])
    if isinstance(raw_snippets, list):
        data["snippets"] = [
            snippet
            for snippet in raw_snippets
            if _is_snippet(snippet)
            and (snippet["folder_id"] is None or snippet["folder_id"] in folder_ids)
        ]

    raw_history = raw.get("clipboard_history", [])
    if isinstance(raw_history, list):
        data["clipboard_history"] = [
            item for item in raw_history if isinstance(item, str)
        ][:10]

    return data


def record_clipboard_text(data: AppData, text: str) -> bool:
    clean_text = text.strip()
    if not clean_text:
        return False

    if data["clipboard_history"] and data["clipboard_history"][0] == clean_text:
        return False

    data["clipboard_history"] = [clean_text, *data["clipboard_history"]][:10]
    return True


def add_folder(data: AppData, name: str) -> Folder:
    folder_name = _require_folder_name(name)
    folder = {"id": uuid4().hex, "name": folder_name}
    data["folders"].append(folder)
    return folder


def update_folder(data: AppData, folder_id: str, name: str) -> Folder | None:
    folder_name = _require_folder_name(name)
    folder = find_folder(data, folder_id)
    if folder is None:
        return None

    folder["name"] = folder_name
    return folder


def delete_folder(data: AppData, folder_id: str) -> Folder | None:
    folder = find_folder(data, folder_id)
    if folder is None:
        return None

    data["folders"].remove(folder)
    data["snippets"] = [
        snippet for snippet in data["snippets"] if snippet["folder_id"] != folder_id
    ]
    return folder


def add_snippet(
    data: AppData,
    *,
    text: str,
    title: str = "",
    folder_id: str | None = None,
) -> Snippet:
    snippet_text = _require_snippet_text(text)
    _validate_folder_id(data, folder_id)

    snippet = {
        "id": uuid4().hex,
        "text": snippet_text,
        "title": title.strip(),
        "folder_id": folder_id,
    }
    data["snippets"].append(snippet)
    return snippet


def update_snippet(
    data: AppData,
    snippet_id: str,
    *,
    text: str,
    title: str,
    folder_id: str | None,
) -> Snippet | None:
    snippet_text = _require_snippet_text(text)
    _validate_folder_id(data, folder_id)

    snippet = find_snippet(data, snippet_id)
    if snippet is None:
        return None

    snippet["text"] = snippet_text
    snippet["title"] = title.strip()
    snippet["folder_id"] = folder_id
    return snippet


def delete_snippet(data: AppData, snippet_id: str) -> Snippet | None:
    snippet = find_snippet(data, snippet_id)
    if snippet is None:
        return None

    data["snippets"].remove(snippet)
    return snippet


def find_folder(data: AppData, folder_id: str) -> Folder | None:
    return next(
        (folder for folder in data["folders"] if folder["id"] == folder_id),
        None,
    )


def find_snippet(data: AppData, snippet_id: str) -> Snippet | None:
    return next(
        (snippet for snippet in data["snippets"] if snippet["id"] == snippet_id),
        None,
    )


def snippets_for_folder(data: AppData, folder_id: str | None) -> list[Snippet]:
    return [
        snippet for snippet in data["snippets"] if snippet["folder_id"] == folder_id
    ]


def display_text_for_snippet(snippet: Snippet) -> str:
    title = snippet["title"].strip()
    return title if title else snippet["text"]


def _validate_folder_id(data: AppData, folder_id: str | None) -> None:
    if folder_id is not None and find_folder(data, folder_id) is None:
        raise ValueError("Folder does not exist.")


def _is_folder(value: object) -> TypeGuard[Folder]:
    return (
        isinstance(value, dict)
        and isinstance(value.get("id"), str)
        and isinstance(value.get("name"), str)
        and bool(value["id"])
        and bool(value["name"].strip())
    )


def _is_snippet(value: object) -> TypeGuard[Snippet]:
    return (
        isinstance(value, dict)
        and isinstance(value.get("id"), str)
        and isinstance(value.get("text"), str)
        and isinstance(value.get("title"), str)
        and (value.get("folder_id") is None or isinstance(value.get("folder_id"), str))
        and bool(value["id"])
        and bool(value["text"].strip())
    )


def _require_folder_name(name: str) -> str:
    folder_name = name.strip()
    if not folder_name:
        raise ValueError("Folder name is required.")
    return folder_name


def _require_snippet_text(text: str) -> str:
    snippet_text = text.strip()
    if not snippet_text:
        raise ValueError("Snippet text is required.")
    return snippet_text
