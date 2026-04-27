from __future__ import annotations

import os
from typing import Dict


def load_agent_weights() -> Dict[str, float]:
    # Reads AGENT_WEIGHTS env var, supports formats like:
    #   gemini=1.0,mistral=0.8,groq=1.5
    raw = os.environ.get("AGENT_WEIGHTS", "")
    if not raw:
        return {}
    weights: Dict[str, float] = {}
    for segment in raw.split(","):
        if not segment:
            continue
        if '=' in segment:
            k, v = segment.split('=', 1)
        elif ':' in segment:
            k, v = segment.split(':', 1)
        else:
            continue
        k = k.strip()
        try:
            weights[k] = float(v.strip())
        except ValueError:
            continue
    return weights
