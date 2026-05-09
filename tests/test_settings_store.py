from my_clipboard.settings_store import DEFAULT_SETTINGS, load_settings, save_settings


def test_load_settings_returns_defaults_when_file_is_missing(tmp_path):
    path = tmp_path / "missing.json"

    assert load_settings(path) == {
        "autostart_enabled": False,
        "clipboard_history_enabled": True,
    }


def test_save_settings_and_load_settings_round_trip(tmp_path):
    path = tmp_path / "nested" / "settings.json"
    settings = {
        "autostart_enabled": True,
        "clipboard_history_enabled": False,
    }

    save_settings(path, settings)

    assert load_settings(path) == settings


def test_load_settings_returns_defaults_for_bad_json(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{bad", encoding="utf-8")

    assert load_settings(path) == DEFAULT_SETTINGS


def test_load_settings_returns_defaults_for_non_dict_json(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("[]", encoding="utf-8")

    assert load_settings(path) == DEFAULT_SETTINGS


def test_load_settings_keeps_bool_values_from_dict(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(
        '{"autostart_enabled": true, "clipboard_history_enabled": false}',
        encoding="utf-8",
    )

    assert load_settings(path) == {
        "autostart_enabled": True,
        "clipboard_history_enabled": False,
    }


def test_load_settings_uses_defaults_for_non_bool_values(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(
        '{"autostart_enabled": "true", "clipboard_history_enabled": "false"}',
        encoding="utf-8",
    )

    assert load_settings(path) == {
        "autostart_enabled": False,
        "clipboard_history_enabled": True,
    }
