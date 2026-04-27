Windows Build Guide: groq-runner.exe

Overview
- Build Windows release for Groq Runner using PyInstaller

Prerequisites
- Windows 10/11
- Python 3.11+
- Internet for PyInstaller

Build steps (summary)
1) Install PyInstaller if needed
2) Build exe:
   pyinstaller --noconsole --onefile --name groq-runner scripts/run_local_launcher.py
3) Check dist/groq-runner.exe
4) Run exe and test UI at http://localhost:5000
