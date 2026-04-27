import os
from dataclasses import dataclass
from typing import Dict


@dataclass
class AgentEndpoint:
    name: str
    url: str
    api_key_env: str


@dataclass
class Config:
    workdir: str
    endpoints: Dict[str, AgentEndpoint]


def load_config() -> Config:
    # Workspace directory (default to current directory)
    workdir = os.environ.get("WORKDIR", os.getcwd())

    # Endpoints and API keys are expected to be provided via env vars
    endpoints = {
        "groq": AgentEndpoint(
            name="groq", url=os.environ.get("GROQ_URL", ""), api_key_env="GROQ_API_KEY"
        ),
        "gemini": AgentEndpoint(
            name="gemini", url=os.environ.get("GEMINI_URL", ""), api_key_env="GEMINI_API_KEY"
        ),
        "mistral": AgentEndpoint(
            name="mistral", url=os.environ.get("MISTRAL_URL", ""), api_key_env="MISTRAL_API_KEY"
        ),
        "openrouter": AgentEndpoint(
            name="openrouter", url=os.environ.get("OPENROUTER_URL", ""), api_key_env="OPENROUTER_API_KEY"
        ),
        "huggingface": AgentEndpoint(
            name="huggingface",
            url=os.environ.get("HUGGINGFACE_URL", ""),
            api_key_env="HUGGINGFACE_API_KEY",
        ),
    }

    # Validate that at least some endpoints are configured
    configured = {k: v for k, v in endpoints.items() if v.url}
    if not configured:
        raise ValueError("No AI provider endpoints configured. Set GROQ_URL, GEMINI_URL, etc.")

    return Config(workdir=workdir, endpoints=configured)
