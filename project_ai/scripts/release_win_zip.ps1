<#
  Create a Windows ZIP release artifact locally for the Groq Runner.
  This script bundles the launcher exe and docs for quick manual release.
#>
param([string]$Tag = "latest")

$root = (Split-Path -Parent $MyInvocation.MyCommand.Path)
if (-not (Test-Path (Join-Path $root 'dist'))) {
  Write-Error "dist directory not found. Build the exe first with PyInstaller."
  exit 1
}

$zipPath = Join-Path $root "dist/groq-runner-win-$Tag.zip"

$items = @()
if (Test-Path (Join-Path $root 'dist/groq-runner.exe')) { $items += (Join-Path $root 'dist/groq-runner.exe') }
if (Test-Path (Join-Path $root 'WindowsReadyEnv.env')) { $items += (Join-Path $root 'WindowsReadyEnv.env') }
foreach ($f in @('README_RUNBOOK.md','WindowsBuildGuide.md','WindowsReadyEnv.env')) {
  $p = Join-Path $root $f
  if (Test-Path $p) { $items += $p }
}
if ($items.Count -eq 0) {
  Write-Error "Nothing to zip. Ensure exe and docs exist in repo root/dist."
  exit 1
}

Compress-Archive -Path $items -DestinationPath $zipPath -Force
Write-Host "Created $zipPath"
exit 0
