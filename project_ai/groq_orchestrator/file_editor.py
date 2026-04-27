from __future__ import annotations

from pathlib import Path
from typing import Optional


def read_file(path: str) -> str:
    p = Path(path)
    with p.open("r", encoding="utf-8") as f:
        return f.read()


def write_file(path: str, content: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        f.write(content)


def append_file(path: str, content: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(content)


def list_dir(path: str) -> list[str]:
    p = Path(path)
    if not p.exists() or not p.is_dir():
        raise FileNotFoundError(f"Directory not found: {path}")
    return [str(x) for x in sorted(p.iterdir(), key=lambda p: p.name)]


def make_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)
