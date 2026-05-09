import sys

from my_clipboard import autostart
from my_clipboard.autostart import APP_RUN_NAME, RUN_KEY, build_run_command


class FakeKey:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class FakeWinreg:
    HKEY_CURRENT_USER = "HKCU"
    KEY_READ = 1
    KEY_SET_VALUE = 2
    REG_SZ = 3

    def __init__(self, *, open_key_error=None, query_value_error=None, delete_value_error=None):
        self.open_key_error = open_key_error
        self.query_value_error = query_value_error
        self.delete_value_error = delete_value_error
        self.key = FakeKey()
        self.open_key_calls = []
        self.set_value_ex_calls = []
        self.delete_value_calls = []
        self.query_value_ex_calls = []

    def OpenKey(self, root, path, reserved, access):
        self.open_key_calls.append((root, path, reserved, access))
        if self.open_key_error is not None:
            raise self.open_key_error

        return self.key

    def SetValueEx(self, key, name, reserved, value_type, value):
        self.set_value_ex_calls.append((key, name, reserved, value_type, value))

    def DeleteValue(self, key, name):
        self.delete_value_calls.append((key, name))
        if self.delete_value_error is not None:
            raise self.delete_value_error

    def QueryValueEx(self, key, name):
        self.query_value_ex_calls.append((key, name))
        if self.query_value_error is not None:
            raise self.query_value_error

        return ("value", self.REG_SZ)


def test_build_run_command_quotes_exe_path():
    command = build_run_command(r"C:\Program Files\MyClipboard\my_clipboard.exe")

    assert command == r'"C:\Program Files\MyClipboard\my_clipboard.exe"'


def test_build_run_command_defaults_to_sys_executable(monkeypatch):
    monkeypatch.setattr(autostart.sys, "executable", r"C:\Program Files\MyClipboard\my_clipboard.exe")

    assert build_run_command() == r'"C:\Program Files\MyClipboard\my_clipboard.exe"'


def test_app_run_name_is_my_clipboard():
    assert APP_RUN_NAME == "MyClipboard"


def test_set_autostart_enabled_sets_run_value(monkeypatch):
    fake_winreg = FakeWinreg()
    monkeypatch.setitem(sys.modules, "winreg", fake_winreg)

    autostart.set_autostart_enabled(
        True,
        r"C:\Program Files\MyClipboard\my_clipboard.exe",
    )

    assert fake_winreg.open_key_calls == [
        ("HKCU", RUN_KEY, 0, fake_winreg.KEY_SET_VALUE),
    ]
    assert fake_winreg.set_value_ex_calls == [
        (
            fake_winreg.key,
            APP_RUN_NAME,
            0,
            fake_winreg.REG_SZ,
            r'"C:\Program Files\MyClipboard\my_clipboard.exe"',
        ),
    ]


def test_set_autostart_enabled_deletes_run_value(monkeypatch):
    fake_winreg = FakeWinreg()
    monkeypatch.setitem(sys.modules, "winreg", fake_winreg)

    autostart.set_autostart_enabled(False)

    assert fake_winreg.delete_value_calls == [(fake_winreg.key, APP_RUN_NAME)]


def test_set_autostart_enabled_ignores_missing_run_value(monkeypatch):
    fake_winreg = FakeWinreg(delete_value_error=FileNotFoundError())
    monkeypatch.setitem(sys.modules, "winreg", fake_winreg)

    autostart.set_autostart_enabled(False)

    assert fake_winreg.delete_value_calls == [(fake_winreg.key, APP_RUN_NAME)]


def test_is_autostart_enabled_returns_true_when_value_exists(monkeypatch):
    fake_winreg = FakeWinreg()
    monkeypatch.setitem(sys.modules, "winreg", fake_winreg)

    assert autostart.is_autostart_enabled() is True
    assert fake_winreg.open_key_calls == [
        ("HKCU", RUN_KEY, 0, fake_winreg.KEY_READ),
    ]
    assert fake_winreg.query_value_ex_calls == [
        (fake_winreg.key, APP_RUN_NAME),
    ]


def test_is_autostart_enabled_returns_false_when_key_is_missing(monkeypatch):
    fake_winreg = FakeWinreg(open_key_error=FileNotFoundError())
    monkeypatch.setitem(sys.modules, "winreg", fake_winreg)

    assert autostart.is_autostart_enabled() is False


def test_is_autostart_enabled_returns_false_when_value_is_missing(monkeypatch):
    fake_winreg = FakeWinreg(query_value_error=FileNotFoundError())
    monkeypatch.setitem(sys.modules, "winreg", fake_winreg)

    assert autostart.is_autostart_enabled() is False
