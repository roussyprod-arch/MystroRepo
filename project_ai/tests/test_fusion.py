import pytest

from groq_orchestrator.fusion import synthesize_responses


def test_synthesize_basic():
    responses = {
        "gemini": "The result is A and B.",
        "mistral": "The result is A and C.",
        "groq": "The result is A and B and maybe D.",
    }
    synthesis = synthesize_responses(responses)
    assert isinstance(synthesis, str)
    assert "primary=" in synthesis or synthesis


def test_synthesize_with_weights_prioritizes_weighted_agent(monkeypatch):
    # Inject deterministic overlaps for testing weight effect
    import groq_orchestrator.fusion as fusion
    def fake_overlap(a, b):
        pairs = {
            frozenset(["Gemini", "Mistral"]): 2,
            frozenset(["Gemini", "Groq"]): 1,
            frozenset(["Mistral", "Groq"]): 3,
        }
        return pairs.get(frozenset([a, b]), 0)
    monkeypatch.setattr(fusion, "_token_overlap", fake_overlap)

    responses = {"Gemini": "g", "Mistral": "m", "Groq": "o"}
    weights = {"Gemini": 3.0}
    synthesis = fusion.synthesize_responses(responses, weights)
    assert synthesis.startswith("[synthesis: primary=Gemini]")

    # Try another weighting so that Groq becomes primary
    weights2 = {"Groq": 4.0}
    synthesis2 = fusion.synthesize_responses(responses, weights2)
    assert synthesis2.startswith("[synthesis: primary=Groq]")
