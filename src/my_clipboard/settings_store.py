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


def _default_settings() -> Settings:
    return {
        "autostart_enabled": DEFAULT_SETTINGS["autostart_enabled"],
        "clipboard_history_enabled": DEFAULT_SETTINGS["clipboard_history_enabled"],
    }


def _strict_bool_setting(raw: dict, key: str) -> bool:
    value = raw.get(key, DEFAULT_SETTINGS[key])
    if isinstance(value, bool):
        return value
    return DEFAULT_SETTINGS[key]


def load_settings(path: Path) -> Settings:
    if not path.exists():
        return _default_settings()

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return _default_settings()

    if not isinstance(raw, dict):
        return _default_settings()

    return {
        "autostart_enabled": _strict_bool_setting(raw, "autostart_enabled"),
        "clipboard_history_enabled": _strict_bool_setting(
            raw,
            "clipboard_history_enabled",
        ),
    }


def save_settings(path: Path, settings: Settings) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(f"{path.suffix}.tmp")
    temp_path.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temp_path.replace(path)
