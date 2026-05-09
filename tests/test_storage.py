from my_clipboard.domain import add_folder, create_empty_data
from my_clipboard.storage import load_data, save_data


def test_load_data_returns_empty_data_when_file_is_missing(tmp_path):
    path = tmp_path / "missing.json"

    assert load_data(path) == create_empty_data()


def test_save_data_and_load_data_round_trip_data_with_folder(tmp_path):
    path = tmp_path / "nested" / "data.json"
    data = create_empty_data()
    folder = add_folder(data, "Work")

    save_data(path, data)

    assert load_data(path) == {
        "folders": [folder],
        "snippets": [],
        "clipboard_history": [],
    }


def test_load_data_normalizes_invalid_json_shape_to_empty_data(tmp_path):
    path = tmp_path / "data.json"
    path.write_text('{"folders": "bad"}', encoding="utf-8")

    assert load_data(path) == create_empty_data()
