from __future__ import annotations

import json
import os
from functools import wraps
from datetime import datetime, timedelta
try:
    import jwt
    _JWT_AVAILABLE = True
except Exception:
    jwt = None
    _JWT_AVAILABLE = False

# Allow running without JWT (for development/testing) via DISABLE_JWT env var
DISABLE_JWT = os.environ.get("DISABLE_JWT", "").lower() in ("1", "true", "yes", "on")
from flask import Flask, request, jsonify, render_template, g
from .file_editor import write_file, read_file, list_dir, make_dir

from .orchestrator import run_agents
from .history import log_history, read_history

app = Flask(__name__)
app.config['TEMPLATES_AUTO_RELOAD'] = True


def _load_api_keys() -> dict[str, str]:
    # Returns a mapping token -> user (or 'anonymous' if user not provided)
    keys = os.environ.get("API_KEYS", "")
    mapping: dict[str, str] = {}
    if not keys:
        return mapping
    for segment in keys.split(','):
        segment = segment.strip()
        if not segment:
            continue
        if ':' in segment:
            user, token = segment.split(':', 1)
        elif '=' in segment:
            user, token = segment.split('=', 1)
        else:
            # only token provided
            token = segment
            user = segment
        user = user.strip() or 'anonymous'
        token = token.strip()
        if token:
            mapping[token] = user
    return mapping

def _require_api_key_internal(token_map: dict[str, str]) -> bool:
    if not token_map:
        return True
    token = request.headers.get("X-API-Key")
    if token and token in token_map:
        g.user = token_map[token]
        return True
    return False

# JWT authentication (Phase H)
JWT_SECRET = os.environ.get("JWT_SECRET")
AUTH_CREDENTIALS = os.environ.get("AUTH_CREDENTIALS", "")


def _load_credentials() -> dict[str, str]:
    mapping: dict[str, str] = {}
    if not AUTH_CREDENTIALS:
        return mapping
    for seg in AUTH_CREDENTIALS.split(','):
        seg = seg.strip()
        if not seg:
            continue
        if ':' in seg:
            user, pwd = seg.split(':', 1)
        elif '=' in seg:
            user, pwd = seg.split('=', 1)
        else:
            user, pwd = seg, ''
        mapping[user.strip()] = pwd.strip()
    return mapping


def _validate_credentials(username: str, password: str) -> bool:
    creds = _load_credentials()
    if not creds:
        return False
    return creds.get(username) == password


def generate_token(username: str, expiry_seconds: int = 3600) -> str:
    if not JWT_SECRET:
        raise RuntimeError("JWT_SECRET not configured")
    if not _JWT_AVAILABLE:
        raise RuntimeError("PyJWT is not installed. Install with: pip install PyJWT")
    payload = {
        "sub": username,
        "exp": datetime.utcnow().timestamp() + expiry_seconds,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def require_jwt(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        # NoJWT mode: bypass JWT checks entirely
        if DISABLE_JWT:
            return view_func(*args, **kwargs)
        if not JWT_SECRET:
            return view_func(*args, **kwargs)
        auth = request.headers.get("Authorization", "")
        if auth.lower().startswith("bearer "):
            token = auth[7:]
            if _JWT_AVAILABLE:
                try:
                    payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
                    g.user = payload.get("sub")
                    return view_func(*args, **kwargs)
                except Exception:
                    return jsonify({"error": "invalid or expired token"}), 401
            else:
                return jsonify({"error": "JWT library not installed"}), 500
        return jsonify({"error": "missing or invalid Authorization header"}), 401
    return wrapped_view


@app.route('/api/v1/auth', methods=['POST'])
def auth_api():
    data = request.get_json(force=True) or {}
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({"error": "username and password required"}), 400
    if _validate_credentials(username, password):
        try:
            token = generate_token(username)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        return jsonify({"token": token})
    return jsonify({"error": "invalid credentials"}), 401

@app.before_request
def _log_request_start():
    import time
    g.start_time = time.time()
    # capture basic user/token presence for auditing in logs
    token = request.headers.get("X-API-Key")
    g.user_token_present = bool(token)
    g.user = getattr(g, 'user', None)


@app.after_request
def _log_request_end(response):
    try:
        duration = (time.time() - getattr(g, 'start_time', time.time())) * 1000
    except Exception:
        duration = 0
    user = getattr(g, 'user', None) or ('anonymous' if not getattr(g, 'user', None) else g.user)
    method = request.method
    path = request.path
    status = response.status_code
    # Simple stdout log for observability during local development
    print(f"[{status}] {method} {path} | user={user} | duration={duration:.0f}ms | token_present={getattr(g, 'user_token_present', False)}")
    return response


def require_api_key(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        # Support multiple API keys if provided via API_KEYS env var
        token_map = _load_api_keys()
        if token_map:
            if not _require_api_key_internal(token_map):
                return jsonify({"error": "unauthorized"}), 401
        return view_func(*args, **kwargs)
    return wrapped_view


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/v1/chat', methods=['POST'])
@require_api_key
@require_jwt
def chat_api():
    data = request.get_json(force=True) or {}
    prompt = data.get('prompt', '')
    workdir = data.get('workdir')
    simulate = bool(data.get('simulate', False))
    result = run_agents(prompt, workdir=workdir, simulate=simulate)
    # Persist interaction history for auditing and replay (best-effort)
    try:
        log_history(workdir or '.', {
            'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z',
            'prompt': prompt,
            'result': result,
            'simulate': simulate,
        })
    except Exception:
        pass
    # Normalize to JSON serializable already-done structure
    return jsonify(result)


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})


@app.route('/api/v1/edit', methods=['POST'])
@require_api_key
@require_jwt
def edit_file():
    data = request.get_json(force=True) or {}
    path = data.get('path')
    content = data.get('content')
    if not path or content is None:
        return jsonify({"error": "path and content required"}), 400
    try:
        write_file(path, content)
        return jsonify({"status": "ok", "path": path})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/read', methods=['GET'])
@require_api_key
@require_jwt
def read_file_api():
    path = request.args.get('path') if request.args else None
    if not path:
        return jsonify({"error": "path is required"}), 400
    try:
        content = read_file(path)
        return jsonify({"path": path, "content": content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/workspace/list', methods=['GET'])
@require_api_key
@require_jwt
def workspace_list():
    path = request.args.get('path') or os.environ.get('WORKDIR', '.')
    try:
        entries = list_dir(path)
        return jsonify({"path": path, "entries": entries})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/history', methods=['GET'])
@require_api_key
@require_jwt
def history_api():
    path = request.args.get('path') or os.environ.get('WORKDIR', '.')
    try:
        items = read_history(path)
        return jsonify(items)
    except Exception as e:
        return jsonify({"error": str(e)}), 500



@app.route('/api/v1/workspace/new', methods=['POST'])
@require_api_key
@require_jwt
def workspace_new():
    data = request.get_json(force=True) or {}
    path = data.get('path')
    if not path:
        return jsonify({"error": "path required"}), 400
    try:
        make_dir(path)
        return jsonify({"status": "ok", "path": path})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    # Simple dev server; in production, use a proper WSGI server
    app.run(host='0.0.0.0', port=5000)
