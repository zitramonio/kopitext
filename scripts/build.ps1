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

$exePath = "dist\MyClipboard\MyClipboard.exe"

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE"
}

if (-not (Test-Path $exePath)) {
    throw "Expected executable was not found: $exePath"
}

Write-Host "Built $exePath"
