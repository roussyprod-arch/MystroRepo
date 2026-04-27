from __future__ import annotations

import json
import os
from datetime import datetime


def _history_path(workdir: str) -> str:
    base = os.path.abspath(workdir) if workdir else os.getcwd()
    return os.path.join(base, "history.jsonl")


def log_history(workdir: str, entry: dict) -> None:
    path = _history_path(workdir)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({**entry, 'ts': datetime.utcnow().isoformat() + 'Z'}) + "\n")


def read_history(workdir: str) -> list:
    """Read history lines from history.jsonl for a given workspace.
    Returns a list of dicts parsed from JSON lines; invalid lines are ignored."""
    path = _history_path(workdir)
    if not os.path.exists(path):
        return []
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except Exception:
                # skip bad lines
                continue
    return out
