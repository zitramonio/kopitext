# My Clipboard

Local Windows tray app for copying frequently used text snippets.

## Development

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m pytest
python -m my_clipboard
```

## Build

```powershell
.\scripts\build.ps1
```

The built executable is written to `dist\MyClipboard\MyClipboard.exe`.
