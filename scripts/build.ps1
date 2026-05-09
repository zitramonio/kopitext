$ErrorActionPreference = "Stop"

$localPython = ".\.venv\Scripts\python.exe"

if (Test-Path $localPython) {
    $python = $localPython
} else {
    $python = "python"
}

& $python -m PyInstaller `
    --name MyClipboard `
    --windowed `
    --noconfirm `
    --clean `
    --paths src `
    --collect-all PySide6 `
    src/my_clipboard/__main__.py

Write-Host "Built dist\MyClipboard\MyClipboard.exe"
