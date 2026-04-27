from __future__ import annotations

import json
from typing import Any


def normalize_response(data: Any) -> str:
    # Normalize diverse provider responses to a single string form
    if isinstance(data, str):
        return data
    if isinstance(data, dict):
        # Known keys that may carry the actual text
        if "response" in data:
            return str(data["response"])
        if "text" in data:
            return str(data["text"])
        # Fallback: return a compact JSON string
        try:
            return json.dumps(data, ensure_ascii=False)
        except Exception:
            return str(data)
    # Fallback generic cast
    try:
        return str(data)
    except Exception:
        return "<unserializable response>"
