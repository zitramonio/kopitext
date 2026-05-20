from my_clipboard.app_paths import (
    get_app_dir,
    get_data_path,
    get_settings_path,
    migrate_legacy_app_data,
)


def test_app_paths_use_appdata_directory(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))

    assert get_app_dir() == tmp_path / "KopiText"
    assert get_data_path() == tmp_path / "KopiText" / "data.json"
    assert get_settings_path() == tmp_path / "KopiText" / "settings.json"


def test_migrate_legacy_app_data_copies_existing_files_without_overwriting(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    legacy_dir = tmp_path / "MyClipboard"
    app_dir = tmp_path / "KopiText"
    legacy_dir.mkdir()
    app_dir.mkdir()
    (legacy_dir / "data.json").write_text("legacy data", encoding="utf-8")
    (legacy_dir / "settings.json").write_text("legacy settings", encoding="utf-8")
    (app_dir / "settings.json").write_text("current settings", encoding="utf-8")

    migrate_legacy_app_data()

    assert (app_dir / "data.json").read_text(encoding="utf-8") == "legacy data"
    assert (app_dir / "settings.json").read_text(encoding="utf-8") == "current settings"
