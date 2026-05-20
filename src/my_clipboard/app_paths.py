from __future__ import annotations

import os
import shutil
from pathlib import Path


APP_DIR_NAME = "KopiText"
LEGACY_APP_DIR_NAME = "MyClipboard"
DATA_FILENAME = "data.json"
SETTINGS_FILENAME = "settings.json"


def _base_appdata_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    return Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"


def get_app_dir() -> Path:
    return _base_appdata_dir() / APP_DIR_NAME


def get_legacy_app_dir() -> Path:
    return _base_appdata_dir() / LEGACY_APP_DIR_NAME


def get_data_path() -> Path:
    return get_app_dir() / DATA_FILENAME


def get_settings_path() -> Path:
    return get_app_dir() / SETTINGS_FILENAME


def migrate_legacy_app_data() -> None:
    legacy_dir = get_legacy_app_dir()
    app_dir = get_app_dir()
    if not legacy_dir.exists():
        return

    app_dir.mkdir(parents=True, exist_ok=True)
    for filename in (DATA_FILENAME, SETTINGS_FILENAME):
        source = legacy_dir / filename
        target = app_dir / filename
        if source.exists() and not target.exists():
            shutil.copy2(source, target)
