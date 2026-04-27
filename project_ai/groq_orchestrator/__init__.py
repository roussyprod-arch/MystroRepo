"""Groq Orchestrator: simple local multi-agent orchestrator.

This package provides a minimal, local orchestration of several AI providers
as agents. It exposes a tiny chat-like interface that can:
- forward a user prompt to multiple providers (Gemini, Mistral, OpenRouter,
  HuggingFace, GROQ)
- aggregate their responses
- operate in a user-specified local workspace where files can be read/written

The code is intentionally small and dependency-light to be easy to understand and
extend. It reads API keys / endpoints from environment variables so you can keep
secrets out of the code base.
"""

from .orchestrator import run_agents, AgentConfig
__all__ = ["run_agents", "AgentConfig"]

__all__ = ["run_agents", "AgentConfig"]
