import types
import pytest
import groq_orchestrator.orchestrator as orchestrator
from groq_orchestrator.base_agent import BaseAgent


class DummyAgent(BaseAgent):
    def __init__(self, name: str, url: str):
        super().__init__(name, url, "")

    def call(self, prompt: str, context: str | None = None) -> str:
        return f"{self.name}-response-to:{prompt}"


def test_run_agents_with_dummy_agents(monkeypatch):
    # Patch config.load_config to return a minimal config with two endpoints
    dummy_cfg = types.SimpleNamespace(
        workdir=".",
        endpoints={
            "gemini": types.SimpleNamespace(url="http://fake/gemini"),
            "mistral": types.SimpleNamespace(url="http://fake/mistral"),
        },
    )
    import groq_orchestrator.config as config
    monkeypatch.setattr(config, "load_config", lambda: dummy_cfg)

    # Patch _instantiate_agent to return DummyAgent instances
    monkeypatch.setattr(
        orchestrator, "_instantiate_agent", lambda name, url: DummyAgent(name, url)
    )

    # Run with a sample prompt
    result = orchestrator.run_agents("hello world", workdir=None)

    assert "per_agent" in result
    assert any(k.lower() == 'gemini' or k == 'Gemini' for k in result["per_agent"].keys())
    # Synthesis should be a string
    assert isinstance(result.get("synthesis"), str)
    # Durations should be present as a mapping
    assert isinstance(result.get("durations"), dict)


def test_partial_failure_no_crash(monkeypatch):
    # Patch config.load_config to return two endpoints
    dummy_cfg = types.SimpleNamespace(
        workdir=".",
        endpoints={
            "gemini": types.SimpleNamespace(url="http://fake/gemini"),
            "mistral": types.SimpleNamespace(url="http://fake/mistral"),
        },
    )
    import groq_orchestrator.config as config
    monkeypatch.setattr(config, "load_config", lambda: dummy_cfg)

    # Gemini will fail, Mistral will succeed
    class FailingGemini(BaseAgent):
        def __init__(self, name, url):
            super().__init__(name, url, "")
        def call(self, prompt, context=None):
            raise RuntimeError("intentional fail")

    class DummyMistral(BaseAgent):
        def __init__(self, name, url):
            super().__init__(name, url, "")
        def call(self, prompt, context=None):
            return f"{self.name}-ok:{prompt}"

    monkeypatch.setattr(orchestrator, "_instantiate_agent", lambda name, url: FailingGemini(name, url) if name == 'gemini' else DummyMistral(name, url))

    result = orchestrator.run_agents("test prompt", workdir=None)
    # Should not raise and should contain at least mistral result
    assert "per_agent" in result
    per = result["per_agent"]
    assert any(name.lower() == 'mistral' for name in per.keys())
    # Synthesis should still be a string
    assert isinstance(result.get("synthesis"), str)
