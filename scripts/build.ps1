param(
    [int]$MaxPackageSizeMb = 100,
    [switch]$SkipInstaller
)

$ErrorActionPreference = "Stop"

$localPython = ".\.venv\Scripts\python.exe"

if (Test-Path $localPython) {
    $python = $localPython
} else {
    $python = "python"
}

$iconPath = "src\my_clipboard\assets\tray_icon_variant3.ico"
$distRoot = "dist\staging"
$distDir = "$distRoot\MyClipboard"

& $python -m PyInstaller `
    --name MyClipboard `
    --windowed `
    --noconfirm `
    --clean `
    --distpath $distRoot `
    --icon $iconPath `
    --add-data "$iconPath;my_clipboard/assets" `
    --paths src `
    src/my_clipboard/__main__.py

$exePath = "$distDir\MyClipboard.exe"
$packagePath = "dist\MyClipboard.zip"
$installerPath = "dist\installer\MyClipboardSetup.exe"

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE"
}

if (-not (Test-Path $exePath)) {
    throw "Expected executable was not found: $exePath"
}

$rawSize = (Get-ChildItem -LiteralPath $distDir -Recurse -File | Measure-Object Length -Sum).Sum

Remove-Item -LiteralPath $packagePath -Force -ErrorAction SilentlyContinue
Compress-Archive -LiteralPath $distDir -DestinationPath $packagePath -CompressionLevel Optimal

$packageSize = (Get-Item -LiteralPath $packagePath).Length
$packageSizeMb = [math]::Round($packageSize / 1MB, 2)
$rawSizeMb = [math]::Round($rawSize / 1MB, 2)

if ($packageSize -gt ($MaxPackageSizeMb * 1MB)) {
    throw "Package is too large: $packageSizeMb MB (limit: $MaxPackageSizeMb MB)"
}

if (-not $SkipInstaller) {
    $innoCompilerCommand = Get-Command iscc -ErrorAction SilentlyContinue
    $innoCompiler = if ($innoCompilerCommand) {
        $innoCompilerCommand.Source
    } else {
        @(
            "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
            "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
            "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
        ) | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    }

    if ($innoCompiler) {
        & $innoCompiler "installer\MyClipboard.iss"

        if ($LASTEXITCODE -ne 0) {
            throw "Inno Setup failed with exit code $LASTEXITCODE"
        }

        if (-not (Test-Path $installerPath)) {
            throw "Expected installer was not found: $installerPath"
        }

        $installerSize = (Get-Item -LiteralPath $installerPath).Length
        $installerSizeMb = [math]::Round($installerSize / 1MB, 2)

        if ($installerSize -gt ($MaxPackageSizeMb * 1MB)) {
            throw "Installer is too large: $installerSizeMb MB (limit: $MaxPackageSizeMb MB)"
        }

        Write-Host "Built $installerPath ($installerSizeMb MB)"
    } else {
        Write-Host "Inno Setup compiler was not found; skipped installer build."
    }
}

Write-Host "Built $exePath"
Write-Host "Built $packagePath ($packageSizeMb MB compressed, $rawSizeMb MB unpacked)"
