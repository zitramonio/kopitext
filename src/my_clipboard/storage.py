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
    temp_path = path.with_suffix(f"{path.suffix}.tmp")
    temp_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temp_path.replace(path)
