import pytest


def test_load_config_no_endpoints(monkeypatch):
    # Temporarily clear env vars that might configure endpoints
    monkeypatch.delenv('GROQ_URL', raising=False)
    monkeypatch.delenv('GROQ_API_KEY', raising=False)
    monkeypatch.delenv('GEMINI_URL', raising=False)
    monkeypatch.delenv('GEMINI_API_KEY', raising=False)
    monkeypatch.delenv('MISTRAL_URL', raising=False)
    monkeypatch.delenv('MISTRAL_API_KEY', raising=False)
    monkeypatch.delenv('OPENROUTER_URL', raising=False)
    monkeypatch.delenv('OPENROUTER_API_KEY', raising=False)
    monkeypatch.delenv('HUGGINGFACE_URL', raising=False)
    monkeypatch.delenv('HUGGINGFACE_API_KEY', raising=False)

    import importlib
    with pytest.raises(ValueError):
        from groq_orchestrator.config import load_config
        load_config()
