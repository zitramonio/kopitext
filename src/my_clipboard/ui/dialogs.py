from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QTextEdit,
    QVBoxLayout,
)

from my_clipboard.domain import Folder


class FolderDialog(QDialog):
    def __init__(self, parent=None, name: str = "") -> None:
        super().__init__(parent)
        self.setWindowTitle("Папка")

        self.name_input = QLineEdit(name)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QFormLayout(self)
        layout.addRow("Название", self.name_input)
        layout.addRow(buttons)

    def value(self) -> str:
        return self.name_input.text().strip()

    def accept(self) -> None:
        if not self.value():
            QMessageBox.warning(self, "Папка", "Название папки обязательно.")
            return
        super().accept()


class SnippetDialog(QDialog):
    def __init__(
        self,
        parent=None,
        folders: list[Folder] | None = None,
        title: str = "",
        text: str = "",
        folder_id: str | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Фраза")

        self.title_input = QLineEdit(title)
        self.text_input = QTextEdit()
        self.text_input.setPlainText(text)
        self.folder_input = QComboBox()
        self.folder_input.addItem("Без папки", None)
        for folder in folders or []:
            self.folder_input.addItem(folder["name"], folder["id"])

        folder_index = self.folder_input.findData(folder_id)
        if folder_index >= 0:
            self.folder_input.setCurrentIndex(folder_index)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QFormLayout(self)
        layout.addRow("Название", self.title_input)
        layout.addRow("Текст", self.text_input)
        layout.addRow("Папка", self.folder_input)
        layout.addRow(buttons)

    def value(self) -> dict[str, str | None]:
        return {
            "title": self.title_input.text().strip(),
            "text": self.text_input.toPlainText(),
            "folder_id": self.folder_input.currentData(),
        }

    def accept(self) -> None:
        if not self.text_input.toPlainText().strip():
            QMessageBox.warning(self, "Фраза", "Текст фразы обязателен.")
            return
        super().accept()


class SettingsDialog(QDialog):
    def __init__(
        self,
        parent=None,
        *,
        autostart_enabled: bool,
        clipboard_history_enabled: bool,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Настройки")

        self.autostart_checkbox = QCheckBox("Запускать вместе с Windows")
        self.autostart_checkbox.setChecked(autostart_enabled)
        self.history_checkbox = QCheckBox("Сохранять историю буфера обмена")
        self.history_checkbox.setChecked(clipboard_history_enabled)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(self.autostart_checkbox)
        layout.addWidget(self.history_checkbox)
        layout.addWidget(buttons)

    def value(self) -> dict[str, bool]:
        return {
            "autostart_enabled": self.autostart_checkbox.isChecked(),
            "clipboard_history_enabled": self.history_checkbox.isChecked(),
        }
