from __future__ import annotations

import shlex
import sys
from pathlib import Path

from .orchestrator import run_agents


def _help():
    print("""
Groq Orchestrator Chat (local)
Commands:
- type your message and press Enter to run the multi-agent orchestration
- !cd <path>  change working directory for file context (optional)
- !help        show this help
- !exit        quit
""" )


def main():
    workdir = None
    if len(sys.argv) > 1:
        # allow setting an initial working directory via CLI arg
        arg = sys.argv[1]
        if Path(arg).is_dir():
            workdir = str(Path(arg).resolve())
            print(f"[setup] Working directory set to: {workdir}")

    print("Groq Orchestrator: type your prompt below. Type !help for options.")
    while True:
        try:
            prompt = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not prompt:
            continue
        if prompt.lower() in {"!help", "help"}:
            _help()
            continue
        if prompt.lower().startswith("!cd "):
            path = prompt[4:].strip()
            p = Path(path).expanduser()
            if p.is_dir():
                workdir = str(p.resolve())
                print(f"[workdir] changed to {workdir}")
            else:
                print(f"[workdir] path not found: {path}")
            continue
        if prompt.lower() in {"!exit", "exit"}:
            break

        # Run orchestration
        print("[orchestrator] running... (contexts read from context.txt in workdir if present)")
        result = run_agents(prompt, workdir=workdir)
        print("---")
        # result is a dict with per_agent and synthesis
        per_agent = result.get("per_agent", {}) if isinstance(result, dict) else {}
        for name in sorted(per_agent.keys()):
            print(f"[{name}] {per_agent[name]}")
        synthesis = result.get("synthesis") if isinstance(result, dict) else None
        if synthesis:
            print("--- synthesis ---")
            print(synthesis)
        print("---")


if __name__ == "__main__":
    main()
