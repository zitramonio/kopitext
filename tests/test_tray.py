def test_tray_controller_keeps_context_menu_reference(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")

    from PySide6.QtWidgets import QApplication, QWidget

    from my_clipboard.tray import TrayController

    app = QApplication.instance() or QApplication([])
    popup = QWidget()

    controller = TrayController(
        popup,
        quit_callback=lambda: None,
        settings_callback=lambda: None,
    )

    assert app is not None
    assert controller._tray.contextMenu() is controller._menu
    assert [
        action.text()
        for action in controller._menu.actions()
        if not action.isSeparator()
    ] == ["Открыть", "Настройки", "Выход"]
