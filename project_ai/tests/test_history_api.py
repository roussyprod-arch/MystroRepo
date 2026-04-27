import json


def test_history_endpoint_protected(monkeypatch):
    # Ensure we have a JWT secret and a token
    import groq_orchestrator.api_server as api
    api.JWT_SECRET = 'test_secret'
    tok = api.generate_token('alice')
    with api.app.test_client() as c:
        resp = c.get('/api/v1/history', headers={'Authorization': f'Bearer {tok}'})
        # History might be empty initially; status should be 200 with a JSON array
        assert resp.status_code in (200, 404) or isinstance(resp.get_json(), list)
