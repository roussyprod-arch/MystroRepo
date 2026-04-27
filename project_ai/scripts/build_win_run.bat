@echo off
setlocal
echo [WIN] Groq Runner Builder and Launcher
set "SCRIPT_DIR=%~dp0"
set "ROOT_DIR=%SCRIPT_DIR%.."

echo [WIN] Verifying Python is in PATH
where python >nul 2>&1 || (echo [WIN] Python not found in PATH. Install Python 3.11+ and ensure it's on PATH.& goto :eof)

echo [WIN] Ensuring PyInstaller is available
python -m pip install --upgrade pip >nul
python -m pip show pyinstaller >nul 2>&1
if %ERRORLEVEL% neq 0 (
  echo [WIN] PyInstaller not found. Installing...
  python -m pip install pyinstaller
)

echo [WIN] Building executable from launcher script
pyinstaller --noconsole --onefile --name groq-runner "%ROOT_DIR%scripts\run_local_launcher.py"

if exist "%ROOT_DIR%dist\groq-runner.exe" (
  echo [WIN] Build succeeded: %ROOT_DIR%dist\groq-runner.exe
  echo [WIN] You can run the executable or create a shortcut for easy access.
  start "Groq Runner" "%ROOT_DIR%dist\groq-runner.exe"
) else (
  echo [WIN] Build failed. Check PyInstaller outputs for details.
)
endlocal
pause
