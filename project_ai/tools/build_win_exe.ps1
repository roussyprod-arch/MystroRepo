<#
  Windows build script for creating a standalone Groq Runner exe.
  Prerequisites: Python installed, PyInstaller available in PATH.
  This script builds an executable from scripts/run_local_launcher.py.
#>
Param()
{
}

$ErrorActionPreference = 'Stop'

Write-Host "[build-win] Starting Windows exe build for Groq Runner..."

try {
  $env:PYTHONUNBUFFERED = '1'
  python -m pip install --upgrade pip
  if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
    Write-Host "[build-win] Installing pyinstaller..."
    pip install pyinstaller
  }
  $script = Join-Path $PSScriptRoot '..' 'scripts' 'run_local_launcher.py'
  if (-Not (Test-Path $script)) {
    throw "Launcher script not found: $script"
  }
  $distDir = Join-Path $PSScriptRoot '..' 'dist'
  if (Test-Path $distDir) { Remove-Item -Recurse -Force $distDir }
  Write-Host "[build-win] Building executable..."
  pyinstaller --noconsole --onefile --name groq-runner $script
  $exePath = Join-Path $distDir 'groq-runner.exe'
  if (Test-Path $exePath) {
    Write-Host "[build-win] Build succeeded: $exePath"
  } else {
    throw "Build failed: exe not found"
  }
} catch {
  Write-Error $_.Exception.Message
  exit 1
}
