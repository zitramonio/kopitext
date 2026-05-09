# My Clipboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Windows tray `.exe` that opens a compact popup for copying saved text snippets and viewing a local 10-item text clipboard history.

**Architecture:** Keep business logic testable and independent from PySide6. Store data and settings as JSON under `%APPDATA%\MyClipboard`; wire PySide6 UI, tray behavior, and clipboard watching on top of the tested domain layer.

**Tech Stack:** Python 3.11+, PySide6, pytest, PyInstaller, Windows current-user Run registry key.

---

## Current Project State

- Project root: `C:/Projects/my_clipboard`.
- The directory is not a git repository yet.
- Existing files are context and planning docs only.
- Design spec: `C:/Projects/my_clipboard/docs/superpowers/specs/2026-05-09-my-clipboard-design.md`.

## File Structure

Create this structure:

```text
C:/Projects/my_clipboard/
  .gitignore
  README.md
  pyproject.toml
  pytest.ini
  scripts/
    build.ps1
  src/
    my_clipboard/
      __init__.py
      __main__.py
      app.py
      app_paths.py
      autostart.py
      clipboard_history.py
      domain.py
      settings_store.py
      storage.py
      tray.py
      ui/
        __init__.py
        dialogs.py
        popup.py
        style.py
  tests/
    test_app_paths.py
    test_autostart.py
    test_clipboard_history.py
    test_domain.py
    test_settings_store.py
    test_storage.py
```

Responsibilities:

- `domain.py`: pure data operations for folders, snippets, and clipboard history.
- `storage.py`: JSON read/write for the main data file.
- `settings_store.py`: JSON read/write for app settings.
- `app_paths.py`: resolve `%APPDATA%\MyClipboard` paths.
- `autostart.py`: current-user Windows Run registry operations.
- `clipboard_history.py`: PySide6 clipboard listener that delegates filtering to `domain.py`.
- `tray.py`: tray icon, context menu, left-click popup toggle.
- `ui/popup.py`: compact popup list, search, folder navigation, copy actions.
- `ui/dialogs.py`: add/edit dialogs and settings dialog.
- `app.py`: application bootstrap and service wiring.
- `__main__.py`: module entry point.
- `scripts/build.ps1`: PyInstaller build command.

## Task 0: Project Skeleton And Git

**Files:**
- Create: `C:/Projects/my_clipboard/.gitignore`
- Create: `C:/Projects/my_clipboard/README.md`
- Create: `C:/Projects/my_clipboard/pyproject.toml`
- Create: `C:/Projects/my_clipboard/pytest.ini`
- Create: `C:/Projects/my_clipboard/src/my_clipboard/__init__.py`
- Create: `C:/Projects/my_clipboard/src/my_clipboard/ui/__init__.py`

- [ ] **Step 1: Initialize git**

Run:

```powershell
git init
```

Expected: command succeeds and creates `.git/`.

- [ ] **Step 2: Create `.gitignore`**

Write:

```gitignore
.venv/
__pycache__/
*.pyc
.pytest_cache/
build/
dist/
*.spec
*.log
.superpowers/
```

- [ ] **Step 3: Create `pyproject.toml`**

Write:

```toml
[project]
name = "my-clipboard"
version = "0.1.0"
description = "Windows tray clipboard snippet helper"
requires-python = ">=3.11"
dependencies = [
  "PySide6",
]

[project.optional-dependencies]
dev = [
  "pytest",
  "pyinstaller",
]

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
```

- [ ] **Step 4: Create `pytest.ini`**

Write:

```ini
[pytest]
pythonpath = src
testpaths = tests
```

- [ ] **Step 5: Create package markers**

Write `src/my_clipboard/__init__.py`:

```python
"""My Clipboard desktop application."""

__version__ = "0.1.0"
```

Write `src/my_clipboard/ui/__init__.py`:

```python
"""Qt user interface modules."""
```

- [ ] **Step 6: Create `README.md`**

Write:

````markdown
# My Clipboard

Local Windows tray app for copying frequently used text snippets.

## Development

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m pytest
python -m my_clipboard
```

## Build

```powershell
.\scripts\build.ps1
```
````

- [ ] **Step 7: Run baseline test command**

Run:

```powershell
python -m pytest
```

Expected: pytest runs and reports no tests collected or all tests passing.

- [ ] **Step 8: Commit**

Run:

```powershell
git add .gitignore README.md pyproject.toml pytest.ini src/my_clipboard/__init__.py src/my_clipboard/ui/__init__.py
git commit -m "chore: initialize python project"
```

Expected: commit succeeds.

## Task 1: Domain Model And Snippet Operations

**Files:**
- Create: `C:/Projects/my_clipboard/src/my_clipboard/domain.py`
- Create: `C:/Projects/my_clipboard/tests/test_domain.py`

- [ ] **Step 1: Write failing domain tests**

Create `tests/test_domain.py`:

```python
from my_clipboard.domain import (
    add_folder,
    add_snippet,
    create_empty_data,
    delete_folder,
    delete_snippet,
    display_text_for_snippet,
    update_folder,
    update_snippet,
)


def test_create_empty_data_has_expected_shape():
    data = create_empty_data()

    assert data == {"folders": [], "snippets": [], "clipboard_history": []}


def test_add_update_and_delete_folder():
    data = create_empty_data()

    folder = add_folder(data, "Клиенты")
    update_folder(data, folder["id"], "Документы")
    delete_folder(data, folder["id"])

    assert data["folders"] == []


def test_folder_name_is_required():
    data = create_empty_data()

    try:
        add_folder(data, "   ")
    except ValueError as exc:
        assert str(exc) == "Folder name is required."
    else:
        raise AssertionError("Expected ValueError.")


def test_add_update_and_delete_snippet_without_folder():
    data = create_empty_data()

    snippet = add_snippet(data, text="Полный текст", title="")
    update_snippet(data, snippet["id"], text="Новый текст", title="Название", folder_id=None)
    delete_snippet(data, snippet["id"])

    assert data["snippets"] == []


def test_delete_folder_removes_contained_snippets():
    data = create_empty_data()
    folder = add_folder(data, "Клиенты")
    add_snippet(data, text="Текст 1", title="", folder_id=folder["id"])
    add_snippet(data, text="Текст 2", title="", folder_id=None)

    delete_folder(data, folder["id"])

    assert data["folders"] == []
    assert [item["text"] for item in data["snippets"]] == ["Текст 2"]


def test_snippet_text_is_required():
    data = create_empty_data()

    try:
        add_snippet(data, text="   ")
    except ValueError as exc:
        assert str(exc) == "Snippet text is required."
    else:
        raise AssertionError("Expected ValueError.")


def test_display_text_prefers_title_and_falls_back_to_text():
    assert display_text_for_snippet({"title": "Коротко", "text": "Полный текст"}) == "Коротко"
    assert display_text_for_snippet({"title": "", "text": "Полный текст"}) == "Полный текст"
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m pytest tests/test_domain.py -v
```

Expected: FAIL because `my_clipboard.domain` does not exist.

- [ ] **Step 3: Implement `domain.py`**

Create `src/my_clipboard/domain.py`:

```python
from __future__ import annotations

from copy import deepcopy
from typing import Any
from uuid import uuid4

AppData = dict[str, list[dict[str, Any]] | list[str]]


def create_empty_data() -> AppData:
    return {"folders": [], "snippets": [], "clipboard_history": []}


def normalize_data(raw: object) -> AppData:
    if not isinstance(raw, dict):
        return create_empty_data()

    data = create_empty_data()
    folders = raw.get("folders")
    snippets = raw.get("snippets")
    history = raw.get("clipboard_history")

    if isinstance(folders, list):
        data["folders"] = [item for item in folders if _is_folder(item)]
    if isinstance(snippets, list):
        data["snippets"] = [item for item in snippets if _is_snippet(item)]
    if isinstance(history, list):
        data["clipboard_history"] = [item for item in history if isinstance(item, str)][:10]

    return deepcopy(data)


def add_folder(data: AppData, name: str) -> dict[str, str]:
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Folder name is required.")

    folder = {"id": uuid4().hex, "name": clean_name}
    data["folders"].append(folder)
    return folder


def update_folder(data: AppData, folder_id: str, name: str) -> None:
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Folder name is required.")

    folder = find_folder(data, folder_id)
    folder["name"] = clean_name


def delete_folder(data: AppData, folder_id: str) -> None:
    data["folders"] = [item for item in data["folders"] if item["id"] != folder_id]
    data["snippets"] = [item for item in data["snippets"] if item.get("folder_id") != folder_id]


def add_snippet(
    data: AppData,
    *,
    text: str,
    title: str = "",
    folder_id: str | None = None,
) -> dict[str, str | None]:
    clean_text = text.strip()
    if not clean_text:
        raise ValueError("Snippet text is required.")
    _validate_folder_id(data, folder_id)

    snippet = {
        "id": uuid4().hex,
        "folder_id": folder_id,
        "title": title.strip(),
        "text": clean_text,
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
) -> None:
    clean_text = text.strip()
    if not clean_text:
        raise ValueError("Snippet text is required.")
    _validate_folder_id(data, folder_id)

    snippet = find_snippet(data, snippet_id)
    snippet["text"] = clean_text
    snippet["title"] = title.strip()
    snippet["folder_id"] = folder_id


def delete_snippet(data: AppData, snippet_id: str) -> None:
    data["snippets"] = [item for item in data["snippets"] if item["id"] != snippet_id]


def find_folder(data: AppData, folder_id: str) -> dict[str, str]:
    for folder in data["folders"]:
        if folder["id"] == folder_id:
            return folder
    raise KeyError(f"Folder not found: {folder_id}")


def find_snippet(data: AppData, snippet_id: str) -> dict[str, str | None]:
    for snippet in data["snippets"]:
        if snippet["id"] == snippet_id:
            return snippet
    raise KeyError(f"Snippet not found: {snippet_id}")


def snippets_for_folder(data: AppData, folder_id: str | None) -> list[dict[str, str | None]]:
    return [item for item in data["snippets"] if item.get("folder_id") == folder_id]


def display_text_for_snippet(snippet: dict[str, str | None]) -> str:
    title = str(snippet.get("title") or "").strip()
    if title:
        return title
    return str(snippet.get("text") or "")


def _validate_folder_id(data: AppData, folder_id: str | None) -> None:
    if folder_id is None:
        return
    find_folder(data, folder_id)


def _is_folder(item: object) -> bool:
    return isinstance(item, dict) and isinstance(item.get("id"), str) and isinstance(item.get("name"), str)


def _is_snippet(item: object) -> bool:
    return (
        isinstance(item, dict)
        and isinstance(item.get("id"), str)
        and (isinstance(item.get("folder_id"), str) or item.get("folder_id") is None)
        and isinstance(item.get("title"), str)
        and isinstance(item.get("text"), str)
    )
```

- [ ] **Step 4: Run tests**

Run:

```powershell
python -m pytest tests/test_domain.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

Run:

```powershell
git add src/my_clipboard/domain.py tests/test_domain.py
git commit -m "feat: add snippet domain operations"
```

Expected: commit succeeds.

## Task 2: Clipboard History Rules

**Files:**
- Modify: `C:/Projects/my_clipboard/src/my_clipboard/domain.py`
- Create: `C:/Projects/my_clipboard/tests/test_clipboard_history.py`

- [ ] **Step 1: Write failing history tests**

Create `tests/test_clipboard_history.py`:

```python
from my_clipboard.domain import create_empty_data, record_clipboard_text


def test_record_clipboard_text_adds_newest_item_first():
    data = create_empty_data()

    record_clipboard_text(data, "первый")
    record_clipboard_text(data, "второй")

    assert data["clipboard_history"] == ["второй", "первый"]


def test_record_clipboard_text_ignores_empty_text():
    data = create_empty_data()

    record_clipboard_text(data, "   ")

    assert data["clipboard_history"] == []


def test_record_clipboard_text_ignores_consecutive_duplicate():
    data = create_empty_data()

    record_clipboard_text(data, "текст")
    record_clipboard_text(data, "текст")

    assert data["clipboard_history"] == ["текст"]


def test_record_clipboard_text_keeps_max_ten_items():
    data = create_empty_data()

    for index in range(12):
        record_clipboard_text(data, f"text-{index}")

    assert data["clipboard_history"] == [
        "text-11",
        "text-10",
        "text-9",
        "text-8",
        "text-7",
        "text-6",
        "text-5",
        "text-4",
        "text-3",
        "text-2",
    ]
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m pytest tests/test_clipboard_history.py -v
```

Expected: FAIL because `record_clipboard_text` is missing.

- [ ] **Step 3: Add history function to `domain.py`**

Append near the public functions:

```python
def record_clipboard_text(data: AppData, text: str) -> bool:
    clean_text = text.strip()
    if not clean_text:
        return False

    history = data["clipboard_history"]
    if history and history[0] == clean_text:
        return False

    data["clipboard_history"] = [clean_text, *history][:10]
    return True
```

- [ ] **Step 4: Run history and domain tests**

Run:

```powershell
python -m pytest tests/test_domain.py tests/test_clipboard_history.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

Run:

```powershell
git add src/my_clipboard/domain.py tests/test_clipboard_history.py
git commit -m "feat: add clipboard history rules"
```

Expected: commit succeeds.

## Task 3: JSON Storage

**Files:**
- Create: `C:/Projects/my_clipboard/src/my_clipboard/storage.py`
- Create: `C:/Projects/my_clipboard/tests/test_storage.py`

- [ ] **Step 1: Write failing storage tests**

Create `tests/test_storage.py`:

```python
import json

from my_clipboard.domain import add_folder, create_empty_data
from my_clipboard.storage import load_data, save_data


def test_load_data_creates_default_when_file_is_missing(tmp_path):
    path = tmp_path / "data.json"

    data = load_data(path)

    assert data == {"folders": [], "snippets": [], "clipboard_history": []}


def test_save_and_load_data_round_trip(tmp_path):
    path = tmp_path / "data.json"
    data = create_empty_data()
    add_folder(data, "Клиенты")

    save_data(path, data)
    loaded = load_data(path)

    assert loaded == data


def test_load_data_normalizes_invalid_json_shape(tmp_path):
    path = tmp_path / "data.json"
    path.write_text(json.dumps({"folders": "bad"}), encoding="utf-8")

    data = load_data(path)

    assert data == {"folders": [], "snippets": [], "clipboard_history": []}
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m pytest tests/test_storage.py -v
```

Expected: FAIL because `my_clipboard.storage` does not exist.

- [ ] **Step 3: Implement `storage.py`**

Create `src/my_clipboard/storage.py`:

```python
from __future__ import annotations

import json
from pathlib import Path

from my_clipboard.domain import AppData, create_empty_data, normalize_data


def load_data(path: Path) -> AppData:
    if not path.exists():
        return create_empty_data()

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return create_empty_data()

    return normalize_data(raw)


def save_data(path: Path, data: AppData) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(path.suffix + ".tmp")
    temp_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temp_path.replace(path)
```

- [ ] **Step 4: Run tests**

Run:

```powershell
python -m pytest tests/test_storage.py tests/test_domain.py tests/test_clipboard_history.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

Run:

```powershell
git add src/my_clipboard/storage.py tests/test_storage.py
git commit -m "feat: add json storage"
```

Expected: commit succeeds.

## Task 4: App Paths And Settings

**Files:**
- Create: `C:/Projects/my_clipboard/src/my_clipboard/app_paths.py`
- Create: `C:/Projects/my_clipboard/src/my_clipboard/settings_store.py`
- Create: `C:/Projects/my_clipboard/tests/test_app_paths.py`
- Create: `C:/Projects/my_clipboard/tests/test_settings_store.py`

- [ ] **Step 1: Write failing path and settings tests**

Create `tests/test_app_paths.py`:

```python
from my_clipboard.app_paths import get_app_dir, get_data_path, get_settings_path


def test_app_paths_use_appdata(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))

    assert get_app_dir() == tmp_path / "MyClipboard"
    assert get_data_path() == tmp_path / "MyClipboard" / "data.json"
    assert get_settings_path() == tmp_path / "MyClipboard" / "settings.json"
```

Create `tests/test_settings_store.py`:

```python
from my_clipboard.settings_store import load_settings, save_settings


def test_load_settings_returns_defaults_when_missing(tmp_path):
    settings = load_settings(tmp_path / "settings.json")

    assert settings == {"autostart_enabled": False, "clipboard_history_enabled": True}


def test_save_and_load_settings_round_trip(tmp_path):
    path = tmp_path / "settings.json"
    settings = {"autostart_enabled": True, "clipboard_history_enabled": False}

    save_settings(path, settings)

    assert load_settings(path) == settings
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m pytest tests/test_app_paths.py tests/test_settings_store.py -v
```

Expected: FAIL because modules do not exist.

- [ ] **Step 3: Implement `app_paths.py`**

Create `src/my_clipboard/app_paths.py`:

```python
from __future__ import annotations

import os
from pathlib import Path

APP_DIR_NAME = "MyClipboard"


def get_app_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    if appdata:
        return Path(appdata) / APP_DIR_NAME
    return Path.home() / "AppData" / "Roaming" / APP_DIR_NAME


def get_data_path() -> Path:
    return get_app_dir() / "data.json"


def get_settings_path() -> Path:
    return get_app_dir() / "settings.json"
```

- [ ] **Step 4: Implement `settings_store.py`**

Create `src/my_clipboard/settings_store.py`:

```python
from __future__ import annotations

import json
from pathlib import Path
from typing import TypedDict


class Settings(TypedDict):
    autostart_enabled: bool
    clipboard_history_enabled: bool


DEFAULT_SETTINGS: Settings = {
    "autostart_enabled": False,
    "clipboard_history_enabled": True,
}


def load_settings(path: Path) -> Settings:
    if not path.exists():
        return DEFAULT_SETTINGS.copy()

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return DEFAULT_SETTINGS.copy()

    return {
        "autostart_enabled": bool(raw.get("autostart_enabled", False)) if isinstance(raw, dict) else False,
        "clipboard_history_enabled": bool(raw.get("clipboard_history_enabled", True)) if isinstance(raw, dict) else True,
    }


def save_settings(path: Path, settings: Settings) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(path.suffix + ".tmp")
    temp_path.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temp_path.replace(path)
```

- [ ] **Step 5: Run tests**

Run:

```powershell
python -m pytest tests/test_app_paths.py tests/test_settings_store.py tests/test_storage.py tests/test_domain.py tests/test_clipboard_history.py -v
```

Expected: PASS.

- [ ] **Step 6: Commit**

Run:

```powershell
git add src/my_clipboard/app_paths.py src/my_clipboard/settings_store.py tests/test_app_paths.py tests/test_settings_store.py
git commit -m "feat: add app paths and settings"
```

Expected: commit succeeds.

## Task 5: Autostart Registry Service

**Files:**
- Create: `C:/Projects/my_clipboard/src/my_clipboard/autostart.py`
- Create: `C:/Projects/my_clipboard/tests/test_autostart.py`

- [ ] **Step 1: Write failing autostart tests with fake registry**

Create `tests/test_autostart.py`:

```python
from my_clipboard.autostart import APP_RUN_NAME, build_run_command


def test_build_run_command_wraps_exe_path_in_quotes():
    command = build_run_command(r"C:\Program Files\MyClipboard\my_clipboard.exe")

    assert command == r'"C:\Program Files\MyClipboard\my_clipboard.exe"'


def test_run_entry_name_is_stable():
    assert APP_RUN_NAME == "MyClipboard"
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m pytest tests/test_autostart.py -v
```

Expected: FAIL because `my_clipboard.autostart` does not exist.

- [ ] **Step 3: Implement `autostart.py`**

Create `src/my_clipboard/autostart.py`:

```python
from __future__ import annotations

import sys
from pathlib import Path

APP_RUN_NAME = "MyClipboard"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def build_run_command(exe_path: str | Path | None = None) -> str:
    path = Path(exe_path) if exe_path is not None else Path(sys.argv[0])
    return f'"{path}"'


def set_autostart_enabled(enabled: bool, exe_path: str | Path | None = None) -> None:
    import winreg

    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, APP_RUN_NAME, 0, winreg.REG_SZ, build_run_command(exe_path))
        else:
            try:
                winreg.DeleteValue(key, APP_RUN_NAME)
            except FileNotFoundError:
                return


def is_autostart_enabled() -> bool:
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, APP_RUN_NAME)
            return True
    except FileNotFoundError:
        return False
```

- [ ] **Step 4: Run tests**

Run:

```powershell
python -m pytest tests/test_autostart.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

Run:

```powershell
git add src/my_clipboard/autostart.py tests/test_autostart.py
git commit -m "feat: add autostart service"
```

Expected: commit succeeds.

## Task 6: Clipboard Listener Service

**Files:**
- Create: `C:/Projects/my_clipboard/src/my_clipboard/clipboard_history.py`

- [ ] **Step 1: Add clipboard listener**

Create `src/my_clipboard/clipboard_history.py`:

```python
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
```

- [ ] **Step 2: Run existing tests**

Run:

```powershell
python -m pytest -v
```

Expected: PASS.

- [ ] **Step 3: Commit**

Run:

```powershell
git add src/my_clipboard/clipboard_history.py
git commit -m "feat: add clipboard history listener"
```

Expected: commit succeeds.

## Task 7: Popup UI, Dialogs, And Styling

**Files:**
- Create: `C:/Projects/my_clipboard/src/my_clipboard/ui/style.py`
- Create: `C:/Projects/my_clipboard/src/my_clipboard/ui/dialogs.py`
- Create: `C:/Projects/my_clipboard/src/my_clipboard/ui/popup.py`

- [ ] **Step 1: Create shared stylesheet**

Create `src/my_clipboard/ui/style.py`:

```python
APP_STYLE = """
QWidget {
    font-family: Segoe UI;
    font-size: 13px;
    color: #111827;
}
QLineEdit, QTextEdit, QComboBox {
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 6px;
    background: #ffffff;
}
QPushButton {
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 6px 9px;
    background: #ffffff;
}
QPushButton:hover {
    background: #f3f4f6;
}
QListWidget {
    border: 0;
    background: #f8fafc;
}
QListWidget::item {
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    margin: 4px;
    padding: 8px;
    background: #ffffff;
}
QListWidget::item:selected {
    background: #eef2ff;
    color: #111827;
}
"""
```

- [ ] **Step 2: Create dialogs**

Create `src/my_clipboard/ui/dialogs.py`:

```python
from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QTextEdit,
    QVBoxLayout,
)


class FolderDialog(QDialog):
    def __init__(self, parent=None, name: str = "") -> None:
        super().__init__(parent)
        self.setWindowTitle("Папка")
        self.name_input = QLineEdit(name)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QFormLayout(self)
        layout.addRow("Название", self.name_input)
        layout.addRow(buttons)

    def value(self) -> str:
        return self.name_input.text().strip()

    def accept(self) -> None:
        if not self.value():
            QMessageBox.warning(self, "Папка", "Название папки обязательно.")
            return
        super().accept()


class SnippetDialog(QDialog):
    def __init__(self, parent=None, folders=None, title: str = "", text: str = "", folder_id: str | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Фраза")
        self.title_input = QLineEdit(title)
        self.text_input = QTextEdit(text)
        self.folder_input = QComboBox()
        self.folder_input.addItem("Без папки", None)

        for folder in folders or []:
            self.folder_input.addItem(folder["name"], folder["id"])

        index = self.folder_input.findData(folder_id)
        if index >= 0:
            self.folder_input.setCurrentIndex(index)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QFormLayout(self)
        layout.addRow("Название", self.title_input)
        layout.addRow("Текст", self.text_input)
        layout.addRow("Папка", self.folder_input)
        layout.addRow(buttons)

    def value(self) -> dict[str, str | None]:
        return {
            "title": self.title_input.text().strip(),
            "text": self.text_input.toPlainText().strip(),
            "folder_id": self.folder_input.currentData(),
        }

    def accept(self) -> None:
        if not self.value()["text"]:
            QMessageBox.warning(self, "Фраза", "Текст фразы обязателен.")
            return
        super().accept()


class SettingsDialog(QDialog):
    def __init__(self, parent=None, *, autostart_enabled: bool, clipboard_history_enabled: bool) -> None:
        super().__init__(parent)
        self.setWindowTitle("Настройки")
        self.autostart_checkbox = QCheckBox("Запускать вместе с Windows")
        self.autostart_checkbox.setChecked(autostart_enabled)
        self.history_checkbox = QCheckBox("Сохранять историю буфера обмена")
        self.history_checkbox.setChecked(clipboard_history_enabled)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(self.autostart_checkbox)
        layout.addWidget(self.history_checkbox)
        layout.addWidget(buttons)

    def value(self) -> dict[str, bool]:
        return {
            "autostart_enabled": self.autostart_checkbox.isChecked(),
            "clipboard_history_enabled": self.history_checkbox.isChecked(),
        }
```

- [ ] **Step 3: Create popup window**

Create `src/my_clipboard/ui/popup.py`:

```python
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QPushButton,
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
    snippets_for_folder,
    update_folder,
    update_snippet,
)
from my_clipboard.ui.dialogs import FolderDialog, SettingsDialog, SnippetDialog
from my_clipboard.ui.style import APP_STYLE


class PopupWindow(QWidget):
    def __init__(self, data: AppData, settings: dict[str, bool], callbacks: dict[str, object]) -> None:
        super().__init__(None, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        self._data = data
        self._settings = settings
        self._callbacks = callbacks
        self._current_folder_id: str | None = None
        self._showing_history = False

        self.setObjectName("popup")
        self.setFixedSize(360, 460)
        self.setStyleSheet(APP_STYLE)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск")
        self.search.textChanged.connect(self.refresh)

        self.back_button = QPushButton("‹")
        self.back_button.clicked.connect(self.show_root)

        self.add_button = QPushButton("+")
        self.add_button.clicked.connect(self.open_add_menu)

        self.settings_button = QPushButton("⚙")
        self.settings_button.clicked.connect(self.open_settings)

        top = QHBoxLayout()
        top.addWidget(self.back_button)
        top.addWidget(self.search, 1)
        top.addWidget(self.add_button)
        top.addWidget(self.settings_button)

        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self.handle_item_clicked)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addLayout(top)
        layout.addWidget(self.list_widget, 1)
        self.refresh()

    def focusOutEvent(self, event) -> None:
        self.hide()
        super().focusOutEvent(event)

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
        self.back_button.setVisible(self._current_folder_id is not None or self._showing_history)

        if self._showing_history:
            for text in self._data["clipboard_history"]:
                self._add_item(text, {"type": "history", "text": text}, query)
            return

        if self._current_folder_id is None:
            for folder in self._data["folders"]:
                self._add_item(f"📁 {folder['name']}", {"type": "folder", "id": folder["id"]}, query)
            self._add_item("📋 Буфер обмена", {"type": "clipboard"}, query)
            snippets = snippets_for_folder(self._data, None)
        else:
            snippets = snippets_for_folder(self._data, self._current_folder_id)

        for snippet in snippets:
            self._add_item(display_text_for_snippet(snippet), {"type": "snippet", "id": snippet["id"]}, query)

    def _add_item(self, text: str, payload: dict[str, str], query: str) -> None:
        if query and query not in text.casefold():
            return
        item = QListWidgetItem(text)
        item.setData(Qt.ItemDataRole.UserRole, payload)
        self.list_widget.addItem(item)

    def handle_item_clicked(self, item: QListWidgetItem) -> None:
        payload = item.data(Qt.ItemDataRole.UserRole)
        item_type = payload["type"]
        if item_type == "folder":
            self._current_folder_id = payload["id"]
            self._showing_history = False
            self.refresh()
        elif item_type == "clipboard":
            self.show_clipboard_history()
        elif item_type == "snippet":
            snippet = next(item for item in self._data["snippets"] if item["id"] == payload["id"])
            self._callbacks["copy_text"](snippet["text"])
            self.hide()
        elif item_type == "history":
            self._callbacks["copy_text"](payload["text"])
            self.hide()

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
        dialog = SnippetDialog(self, folders=self._data["folders"], folder_id=self._current_folder_id)
        if dialog.exec():
            value = dialog.value()
            add_snippet(self._data, text=value["text"], title=value["title"], folder_id=value["folder_id"])
            self._callbacks["save"]()
            self.refresh()

    def edit_item(self, payload: dict[str, str]) -> None:
        if payload["type"] == "folder":
            folder = next(item for item in self._data["folders"] if item["id"] == payload["id"])
            dialog = FolderDialog(self, name=folder["name"])
            if dialog.exec():
                update_folder(self._data, folder["id"], dialog.value())
                self._callbacks["save"]()
                self.refresh()
        elif payload["type"] == "snippet":
            snippet = next(item for item in self._data["snippets"] if item["id"] == payload["id"])
            dialog = SnippetDialog(
                self,
                folders=self._data["folders"],
                title=snippet["title"],
                text=snippet["text"],
                folder_id=snippet["folder_id"],
            )
            if dialog.exec():
                value = dialog.value()
                update_snippet(self._data, snippet["id"], text=value["text"], title=value["title"], folder_id=value["folder_id"])
                self._callbacks["save"]()
                self.refresh()

    def delete_item(self, payload: dict[str, str]) -> None:
        if payload["type"] == "folder":
            answer = QMessageBox.question(self, "Удалить папку", "Удалить папку и все фразы внутри?")
            if answer == QMessageBox.StandardButton.Yes:
                delete_folder(self._data, payload["id"])
                self._callbacks["save"]()
                self.refresh()
        elif payload["type"] == "snippet":
            delete_snippet(self._data, payload["id"])
            self._callbacks["save"]()
            self.refresh()

    def open_settings(self) -> None:
        dialog = SettingsDialog(
            self,
            autostart_enabled=self._settings["autostart_enabled"],
            clipboard_history_enabled=self._settings["clipboard_history_enabled"],
        )
        if dialog.exec():
            self._callbacks["update_settings"](dialog.value())
```

- [ ] **Step 4: Run existing tests**

Run:

```powershell
python -m pytest -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

Run:

```powershell
git add src/my_clipboard/ui/style.py src/my_clipboard/ui/dialogs.py src/my_clipboard/ui/popup.py
git commit -m "feat: add popup ui"
```

Expected: commit succeeds.

## Task 8: Tray Controller And App Bootstrap

**Files:**
- Create: `C:/Projects/my_clipboard/src/my_clipboard/tray.py`
- Create: `C:/Projects/my_clipboard/src/my_clipboard/app.py`
- Create: `C:/Projects/my_clipboard/src/my_clipboard/__main__.py`

- [ ] **Step 1: Create tray controller**

Create `src/my_clipboard/tray.py`:

```python
from __future__ import annotations

from PySide6.QtCore import QPoint
from PySide6.QtGui import QAction, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon


def create_default_icon() -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill()
    painter = QPainter(pixmap)
    painter.drawText(pixmap.rect(), 0x84, "MC")
    painter.end()
    return QIcon(pixmap)


class TrayController:
    def __init__(self, app: QApplication, popup, open_settings_callback, quit_callback) -> None:
        self._app = app
        self._popup = popup
        self._tray = QSystemTrayIcon(create_default_icon(), app)
        self._tray.setToolTip("My Clipboard")

        menu = QMenu()
        open_action = QAction("Открыть", menu)
        settings_action = QAction("Настройки", menu)
        quit_action = QAction("Выход", menu)
        open_action.triggered.connect(self.toggle_popup)
        settings_action.triggered.connect(open_settings_callback)
        quit_action.triggered.connect(quit_callback)
        menu.addAction(open_action)
        menu.addAction(settings_action)
        menu.addSeparator()
        menu.addAction(quit_action)
        self._tray.setContextMenu(menu)
        self._tray.activated.connect(self._handle_activated)

    def show(self) -> None:
        self._tray.show()

    def _handle_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.toggle_popup()

    def toggle_popup(self) -> None:
        if self._popup.isVisible():
            self._popup.hide()
            return
        self._position_popup()
        self._popup.show()
        self._popup.activateWindow()

    def _position_popup(self) -> None:
        screen = self._app.primaryScreen()
        geometry = screen.availableGeometry()
        x = geometry.right() - self._popup.width() - 12
        y = geometry.bottom() - self._popup.height() - 12
        self._popup.move(QPoint(x, y))
```

- [ ] **Step 2: Create app bootstrap**

Create `src/my_clipboard/app.py`:

```python
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from my_clipboard import autostart
from my_clipboard.app_paths import get_data_path, get_settings_path
from my_clipboard.clipboard_history import ClipboardHistoryService
from my_clipboard.settings_store import Settings, load_settings, save_settings
from my_clipboard.storage import load_data, save_data
from my_clipboard.tray import TrayController
from my_clipboard.ui.popup import PopupWindow


class MyClipboardApp:
    def __init__(self) -> None:
        self.qt_app = QApplication(sys.argv)
        self.qt_app.setQuitOnLastWindowClosed(False)
        self.data_path = get_data_path()
        self.settings_path = get_settings_path()
        self.data = load_data(self.data_path)
        self.settings = load_settings(self.settings_path)
        self.popup = PopupWindow(
            self.data,
            self.settings,
            {
                "save": self.save_data,
                "copy_text": self.copy_text,
                "update_settings": self.update_settings,
            },
        )
        self.clipboard_service = ClipboardHistoryService(
            self.qt_app.clipboard(),
            self.data,
            self.save_data,
            lambda: self.settings["clipboard_history_enabled"],
        )
        self.tray = TrayController(self.qt_app, self.popup, self.popup.open_settings, self.quit)

    def save_data(self) -> None:
        save_data(self.data_path, self.data)

    def save_settings(self) -> None:
        save_settings(self.settings_path, self.settings)

    def copy_text(self, text: str) -> None:
        self.qt_app.clipboard().setText(text)

    def update_settings(self, settings: Settings) -> None:
        self.settings.update(settings)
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
    app = MyClipboardApp()
    return app.run()
```

- [ ] **Step 3: Create module entry point**

Create `src/my_clipboard/__main__.py`:

```python
from __future__ import annotations

import sys

from my_clipboard.app import main


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run unit tests**

Run:

```powershell
python -m pytest -v
```

Expected: PASS.

- [ ] **Step 5: Run app from Python**

Run:

```powershell
python -m my_clipboard
```

Expected:

- Tray icon appears.
- No main window appears.
- Left-click tray icon opens popup near lower-right screen corner.
- Right-click tray icon shows menu.

- [ ] **Step 6: Commit**

Run:

```powershell
git add src/my_clipboard/tray.py src/my_clipboard/app.py src/my_clipboard/__main__.py
git commit -m "feat: wire tray application"
```

Expected: commit succeeds.

## Task 9: Build Script For Windowed `.exe`

**Files:**
- Create: `C:/Projects/my_clipboard/scripts/build.ps1`
- Modify: `C:/Projects/my_clipboard/README.md`

- [ ] **Step 1: Create build script**

Create `scripts/build.ps1`:

```powershell
$ErrorActionPreference = "Stop"

python -m PyInstaller `
  --name MyClipboard `
  --windowed `
  --noconfirm `
  --clean `
  --paths src `
  --collect-all PySide6 `
  src/my_clipboard/__main__.py

Write-Host "Built dist\MyClipboard\MyClipboard.exe"
```

- [ ] **Step 2: Update README with build result**

Append:

````markdown

The built executable is created at:

```text
dist\MyClipboard\MyClipboard.exe
```
````

- [ ] **Step 3: Run tests before build**

Run:

```powershell
python -m pytest -v
```

Expected: PASS.

- [ ] **Step 4: Build `.exe`**

Run:

```powershell
.\scripts\build.ps1
```

Expected:

- PyInstaller finishes successfully.
- `dist\MyClipboard\MyClipboard.exe` exists.

- [ ] **Step 5: Run built `.exe`**

Run from PowerShell:

```powershell
Start-Process .\dist\MyClipboard\MyClipboard.exe
```

Expected:

- No terminal window opens for the app.
- Tray icon appears.
- Popup opens on left tray-icon click.

- [ ] **Step 6: Commit**

Run:

```powershell
git add scripts/build.ps1 README.md
git commit -m "build: add pyinstaller script"
```

Expected: commit succeeds.

## Task 10: Manual Verification Pass

**Files:**
- Modify only files required by issues found during verification.

- [ ] **Step 1: Verify add/edit/delete folders**

Run:

```powershell
python -m my_clipboard
```

Expected:

- `+` -> `Папка` creates a folder.
- Right-click a folder -> `Редактировать` renames it.
- Right-click a folder -> `Удалить` asks for confirmation and deletes it.

- [ ] **Step 2: Verify add/edit/delete snippets**

Expected:

- `+` -> `Фраза` creates a snippet with optional title.
- Snippet without title displays the beginning of its text.
- Right-click a snippet -> `Редактировать` changes title, text, and folder.
- Right-click a snippet -> `Удалить` removes it.

- [ ] **Step 3: Verify copy behavior**

Expected:

- Clicking a snippet copies its full text to the Windows clipboard.
- Popup hides after copying.
- Pasting into Notepad inserts the copied full text.

- [ ] **Step 4: Verify clipboard history**

Expected:

- Copy text outside the app.
- Open `Буфер обмена`.
- The copied text appears at the top.
- Consecutive duplicate text is not added twice.
- More than 10 copied texts leaves only the newest 10.
- Restarting the app keeps the history.

- [ ] **Step 5: Verify settings**

Expected:

- Turning clipboard history off stops collecting new values.
- Turning it back on resumes collection.
- Existing history remains until cleared.
- Turning autostart on writes the `MyClipboard` Run registry value.
- Turning autostart off removes the `MyClipboard` Run registry value.

- [ ] **Step 6: Verify `.exe` behavior**

Run:

```powershell
Start-Process .\dist\MyClipboard\MyClipboard.exe
```

Expected:

- App starts without an extra terminal window.
- Tray icon appears.
- Popup opens and functions like the Python run.

- [ ] **Step 7: Run final automated tests**

Run:

```powershell
python -m pytest -v
```

Expected: PASS.

- [ ] **Step 8: Commit verification fixes**

If files changed during verification, run:

```powershell
git add src tests README.md scripts
git commit -m "fix: polish desktop verification issues"
```

Expected: commit succeeds when there are changes. If there are no changes, skip this command.

## Self-Review

Spec coverage:

- `.exe` without console: Task 9.
- Tray: Task 8.
- Compact popup variant B: Task 7.
- One-level folders: Task 1 and Task 7.
- Snippets in root and folders: Task 1 and Task 7.
- Add/edit/delete folders and snippets: Task 1 and Task 7.
- Copy on click: Task 7 and Task 8.
- Last 10 text clipboard values: Task 2 and Task 6.
- Persistence after restart: Task 3 and Task 4.
- Settings for autostart and history: Task 4, Task 5, Task 7, Task 8.
- Local-only behavior: no task adds network access.

Placeholder scan:

- No placeholder markers are intentionally left.
- No task depends on files not listed in the file structure.

Type consistency:

- `AppData` is defined in `domain.py` and reused by `storage.py`, `clipboard_history.py`, and UI modules.
- Settings keys are `autostart_enabled` and `clipboard_history_enabled` in every task.
- Clipboard history key is `clipboard_history` in every task.
