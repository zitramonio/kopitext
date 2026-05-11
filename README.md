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

The staged executable is written to `dist\staging\MyClipboard\MyClipboard.exe`.
The portable package is written to `dist\MyClipboard.zip` and must stay under 100 MB.
If Inno Setup is installed, the installer is written to `dist\installer\MyClipboardSetup.exe`.
