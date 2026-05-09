from __future__ import annotations

import sys
from pathlib import Path


APP_RUN_NAME = "MyClipboard"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def build_run_command(exe_path: str | Path | None = None) -> str:
    path = Path(sys.executable) if exe_path is None else Path(exe_path)

    return f'"{path}"'


def set_autostart_enabled(enabled: bool, exe_path: str | Path | None = None) -> None:
    import winreg

    with winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        RUN_KEY,
        0,
        winreg.KEY_SET_VALUE,
    ) as key:
        if enabled:
            winreg.SetValueEx(
                key,
                APP_RUN_NAME,
                0,
                winreg.REG_SZ,
                build_run_command(exe_path),
            )
            return

        try:
            winreg.DeleteValue(key, APP_RUN_NAME)
        except FileNotFoundError:
            pass


def is_autostart_enabled() -> bool:
    import winreg

    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            RUN_KEY,
            0,
            winreg.KEY_READ,
        ) as key:
            winreg.QueryValueEx(key, APP_RUN_NAME)
    except FileNotFoundError:
        return False

    return True
