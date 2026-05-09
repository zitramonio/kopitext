from my_clipboard.domain import create_empty_data, record_clipboard_text


def test_record_clipboard_text_adds_new_text_to_front():
    data = create_empty_data()

    changed = record_clipboard_text(data, "hello")

    assert changed is True
    assert data["clipboard_history"] == ["hello"]


def test_record_clipboard_text_preserves_text_edges_and_newline():
    data = create_empty_data()

    changed = record_clipboard_text(data, " hello\n ")

    assert changed is True
    assert data["clipboard_history"] == [" hello\n "]


def test_record_clipboard_text_ignores_blank_text():
    data = create_empty_data()

    assert record_clipboard_text(data, "") is False
    assert record_clipboard_text(data, "   ") is False
    assert data["clipboard_history"] == []


def test_record_clipboard_text_ignores_consecutive_duplicate():
    data = create_empty_data()

    assert record_clipboard_text(data, "hello") is True
    assert record_clipboard_text(data, " hello ") is True
    assert record_clipboard_text(data, " hello ") is False

    assert data["clipboard_history"] == [" hello ", "hello"]


def test_record_clipboard_text_keeps_maximum_ten_items():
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
