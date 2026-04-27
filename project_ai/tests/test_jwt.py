import os
import types


def test_jwt_auth_endpoints_protected(monkeypatch):
    # Ensure JWT secret is configured before importing app
    os.environ['JWT_SECRET'] = 'test_secret'
    from groq_orchestrator.api_server import app, generate_token
    # Patch config to provide minimal endpoints for the test
    dummy_cfg = types.SimpleNamespace(
        workdir='.',
        endpoints={
            'gemini': types.SimpleNamespace(url='http://fake/gemini'),
            'mistral': types.SimpleNamespace(url='http://fake/mistral'),
        }
    )
    monkeypatch.setattr('groq_orchestrator.config.load_config', lambda: dummy_cfg)
    token = generate_token('alice')
    with app.test_client() as c:
        resp = c.post(
            '/api/v1/chat',
            headers={'Authorization': f'Bearer {token}'},
            json={'prompt': 'ping', 'simulate': True},
        )
        assert resp.status_code == 200
        data = resp.get_json()
        assert isinstance(data, dict)


def test_jwt_auth_missing_token(monkeypatch):
    os.environ['JWT_SECRET'] = 'test_secret'
    from groq_orchestrator.api_server import app
    dummy_cfg = types.SimpleNamespace(
        workdir='.',
        endpoints={
            'gemini': types.SimpleNamespace(url='http://fake/gemini'),
        }
    )
    monkeypatch.setattr('groq_orchestrator.config.load_config', lambda: dummy_cfg)
    with app.test_client() as c:
        resp = c.post(
            '/api/v1/chat',
            json={'prompt': 'ping', 'simulate': True},
        )
        assert resp.status_code == 401
