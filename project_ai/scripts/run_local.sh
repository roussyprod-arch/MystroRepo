#!/usr/bin/env bash
set -euo pipefail

echo "[run_local] Starting Groq Orchestrator (local) using API server..."
if [ -f .env ]; then
  echo "[run_local] Loading environment variables from .env"
  set -a
  # shellcheck disable=SC1090
  source <(grep -v '^#' .env | sed '/^$/d' | tr -d '\r')
  set +a
fi
python -m groq_orchestrator.api_server
