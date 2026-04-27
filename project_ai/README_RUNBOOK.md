# Runbook: Local Groq Orchestrator

- Purpose: Local multi-agent orchestrator with a chat UI and local file editing capabilities.
- Start without Docker: use Python virtualenv and the API/UI as described in Phase D.
- Optional: Use the included run_local.sh / run_local.ps1 / run_local_launcher.py to bootstrap environment variables from a .env file and start the API server easily.

- Quick start:
  1) Create and activate a virtualenv.
  2) Install dependencies: pip install -r groq_orchestrator/requirements.txt
  3) Prepare environment variables in a .env file (endpoints, API keys, AGENT_WEIGHTS, API_SERVER_KEY if you want authentication).
   4) Start server: use the UI or run one of the launcher options:
      - macOS/Linux: bash scripts/run_local.sh
      - Windows: run_local.bat
      - Or: python3 scripts/run_local_launcher.py
  5) Optional: run local startup script:
   - macOS/Linux: bash scripts/run_local.sh
   - Windows: run_local.bat or powershell -ExecutionPolicy Bypass -File scripts/run_local_launcher.py

- Endpoints:
  - POST /api/v1/chat
  - POST /api/v1/edit
  - GET  /api/v1/read
  - GET  /health

- UI:
  - http://localhost:5000

- Security:
  - Optional API server keys (API_SERVER_KEY or API_KEYS) are supported; example in code.
- Notes: This is a local development setup. Do not expose keys in public repos.
