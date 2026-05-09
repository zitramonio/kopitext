APP_STYLE = """
QWidget {
    font-family: Segoe UI;
    font-size: 13px;
    color: #111827;
    background: #f8fafc;
}
QLineEdit, QTextEdit, QComboBox {
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 6px;
    background: #ffffff;
}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border: 1px solid #6b7280;
}
QPushButton {
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 6px 9px;
    background: #ffffff;
}
QPushButton:hover {
    background: #f3f4f6;
}
QPushButton:pressed {
    background: #e5e7eb;
}
QListWidget {
    border: 0;
    background: #f8fafc;
    outline: 0;
}
QListWidget::item {
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    margin: 4px;
    padding: 8px;
    background: #ffffff;
}
QListWidget::item:hover {
    background: #f9fafb;
}
QListWidget::item:selected {
    background: #eef2ff;
    color: #111827;
}
"""
