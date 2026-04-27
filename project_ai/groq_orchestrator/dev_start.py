from __future__ import annotations

import os
import sys
from pathlib import Path


def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' not in line:
            continue
        k, v = line.split('=', 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and v:
            os.environ.setdefault(k, v)


def main():
    # Load .env in the project root if present
    root = Path(__file__).resolve().parents[1]  # groq_orchestrator/.. -> project root
    env_path = root / '.env'
    load_env_file(env_path)

    # Ensure Python is available
    python = sys.executable
    module = "groq_orchestrator.api_server"
    # Execute the Flask development server as a new process with env loaded
    os.execv(python, [python, "-m", module])


if __name__ == '__main__':
    main()
