from my_clipboard.autostart import APP_RUN_NAME, build_run_command


def test_build_run_command_quotes_exe_path():
    command = build_run_command(r"C:\Program Files\MyClipboard\my_clipboard.exe")

    assert command == r'"C:\Program Files\MyClipboard\my_clipboard.exe"'


def test_app_run_name_is_my_clipboard():
    assert APP_RUN_NAME == "MyClipboard"
