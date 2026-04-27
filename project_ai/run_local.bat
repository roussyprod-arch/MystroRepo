@echo off
setlocal
rem Simple Windows launcher to run the local API server
if exist venv\Scripts\activate.bat (
  call venv\Scripts\activate.bat
)
python -m groq_orchestrator.api_server
pause
