import os
from groq_orchestrator.weights import load_agent_weights


def test_load_agent_weights_parses_equal_sign_and_commas(monkeypatch):
    monkeypatch.setenv("AGENT_WEIGHTS", "gemini=1.2,mistral=0.8,groq=1.5")
    weights = load_agent_weights()
    assert weights.get("gemini") == 1.2
    assert weights.get("mistral") == 0.8
    assert weights.get("groq") == 1.5
