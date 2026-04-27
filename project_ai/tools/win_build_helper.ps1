<#
  Simple helper to build groq-runner.exe on Windows using PyInstaller.
  Usage: open PowerShell and run this script.
  Assumes Python and PyInstaller will be installed or installed by this script.
#>
param()
{
}

Set-StrictMode -Version Latest

$ErrorActionPreference = 'Stop'

Write-Host "[win-build] Ensuring PyInstaller is installed..."
if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
  pip install pyinstaller
}

$script = Join-Path $PSScriptRoot '..' 'scripts' 'run_local_launcher.py'
if (-not (Test-Path $script)) {
  Write-Error "Launcher script not found: $script"
  exit 1
}

Write-Host "[win-build] Running PyInstaller on $script"
pyinstaller --noconsole --onefile --name groq-runner "$script"

if (Test-Path (Join-Path (Join-Path $PSScriptRoot '..' 'dist') 'groq-runner.exe')) {
  Write-Host "[win-build] Build succeeded: dist\groq-runner.exe"
} else {
  Write-Error "[win-build] Build failed. Check PyInstaller output for details."
  exit 1
}
