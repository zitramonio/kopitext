from my_clipboard.app_paths import get_app_dir, get_data_path, get_settings_path


def test_app_paths_use_appdata_directory(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))

    assert get_app_dir() == tmp_path / "MyClipboard"
    assert get_data_path() == tmp_path / "MyClipboard" / "data.json"
    assert get_settings_path() == tmp_path / "MyClipboard" / "settings.json"
