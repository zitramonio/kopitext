from __future__ import annotations

import os
from pathlib import Path


APP_DIR_NAME = "MyClipboard"


def get_app_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    base_dir = Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"

    return base_dir / APP_DIR_NAME


def get_data_path() -> Path:
    return get_app_dir() / "data.json"


def get_settings_path() -> Path:
    return get_app_dir() / "settings.json"
