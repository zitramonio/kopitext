from PySide6.QtWidgets import QApplication, QWidget

from my_clipboard.tray import TrayController, create_tray_icon, tray_icon_path


def test_tray_controller_keeps_context_menu_reference(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    popup = QWidget()

    controller = TrayController(
        popup,
        quit_callback=lambda: None,
        settings_callback=lambda: None,
    )

    assert app is not None
    assert controller._tray.contextMenu() is controller._menu
    assert controller._tray.toolTip() == "КопиТекст"
    assert [
        action.text()
        for action in controller._menu.actions()
        if not action.isSeparator()
    ] == ["Открыть", "Настройки", "Выход"]


def test_tray_icon_uses_packaged_icon_file(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])

    icon_path = tray_icon_path()

    assert app is not None
    assert icon_path.name == "tray_icon_variant3.ico"
    assert icon_path.exists()
    assert not create_tray_icon().isNull()
