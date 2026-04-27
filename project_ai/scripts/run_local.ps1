param()
{
  [CmdletBinding()]
  param([string]$EnvPath = ".env")
}

$path = if ($args -and $args[0]) { $args[0] } else { ".env" }
if (Test-Path $path) {
  Get-Content $path | ForEach-Object {
    if ($_ -match '^(.*?)=(.*)$') {
      $name = $matches[1].Trim()
      $val = $matches[2].Trim()
      if ($name) { [System.Environment]::SetEnvironmentVariable($name, $val, [System.EnvironmentVariableTarget]::Process) }
    }
  }
}
python -m groq_orchestrator.api_server
