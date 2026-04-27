#!/usr/bin/env python3
"""Launcher: read .env (KEY=VALUE), set env vars, then launch the API server.

This provides a simple, cross-platform launcher to run the local Groq orchestrator
without requiring Docker. It loads environment variables from a .env file in the
project root (if present) and then starts the Flask API server.
"""
import os
import sys
import logging
import threading
import time
import webbrowser
import logging
from pathlib import Path
import threading
import time
import webbrowser
import threading
import time
import webbrowser
from pathlib import Path
import subprocess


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
        if k:
            os.environ.setdefault(k, v)


def _collect_env_paths():
    # Collect potential .env locations for robustness with executables
    paths: list[Path] = []
    # 1) current working directory
    paths.append(Path.cwd() / '.env')
    # 2) location of the launcher script
    try:
        paths.append(Path(__file__).resolve().parent.parent / '.env')
        paths.append(Path(__file__).resolve().parent / '.env')
    except Exception:
        pass
    # 3) PyInstaller onefile temp extraction dir
    meipass = getattr(sys, '_MEIPASS', None)
    if meipass:
        paths.append(Path(meipass).parent / '.env')
    # 4) repo root fallback (if you run from a checked-out repo)
    try:
        paths.append(Path(__file__).resolve().parents[2] / '.env')
    except Exception:
        pass
    return [p for p in paths if p.exists()]


def main():
    # Initialize logging to capture launcher output even if console closes
    root = Path(__file__).resolve().parents[1]
    log_dir = root / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / 'launcher.log'
    logging.basicConfig(
        filename=str(log_path),
        level=logging.INFO,
        format='%(asctime)s %(levelname)s %(message)s',
    )
    logging.info("Launcher started. project_root=%s", str(root))

    # Load environment variables from any known .env locations
    for env_path in _collect_env_paths():
        load_env_file(env_path)

    # Launch the API server
    cmd = [sys.executable, "-m", "groq_orchestrator.api_server"]
    print("[launcher] Launching:", " ".join(cmd))
    logging.info("Launching: %s", " ".join(cmd))
    # Optionally open the browser automatically after start
    open_browser = os.environ.get("OPEN_BROWSER", "1").lower() not in ("0", "false")
    if open_browser:
        def _open_browser():
            try:
                time.sleep(2)
                url = os.environ.get("OPEN_BROWSER_URL", "http://localhost:5000")
                webbrowser.open(url)
            except Exception:
                pass
        t = threading.Thread(target=_open_browser, daemon=True)
        t.start()
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    except Exception as e:
        logging.exception("Failed to start API server: %s", e)
        print("Launcher error: Failed to start API server: ", e)
        return
    try:
        # Forward output to the current stdout
        for line in proc.stdout:
            print(line, end="")
    except KeyboardInterrupt:
        pass
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        logging.info("Launcher exited with code %s", getattr(proc, 'returncode', None))

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        logging.exception("Unhandled exception in launcher: %s", e)
        print("Launcher crashed: ", e)
        sys.exit(1)
