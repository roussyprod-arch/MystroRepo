from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Optional

import os

from .config import load_config
from .base_agent import BaseAgent
from .providers.gemini import GeminiAgent
from .providers.mistral import MistralAgent
from .providers.openrouter import OpenRouterAgent
from .providers.huggingface import HuggingFaceAgent
from .providers.groq import GroqAgent
from .fusion import synthesize_responses
from .weights import load_agent_weights


AgentConfig = Dict[str, str]


def _instantiate_agent(name: str, url: str) -> BaseAgent:
    if name == "gemini":
        return GeminiAgent(url)
    if name == "mistral":
        return MistralAgent(url)
    if name == "openrouter":
        return OpenRouterAgent(url)
    if name == "huggingface":
        return HuggingFaceAgent(url)
    if name == "groq":
        return GroqAgent(url)
    raise ValueError(f"Unknown agent: {name}")


def run_agents(prompt: str, workdir: Optional[str] = None, simulate: bool = False) -> Dict[str, object]:
    cfg = load_config()
    # If a specific workdir is requested, use it; otherwise fall back to config
    if workdir:
        cfg.workdir = workdir

    # Prepare agents
    agents: List[BaseAgent] = []
    for name, ep in cfg.endpoints.items():
        agents.append(_instantiate_agent(name, ep.url))

    # Optional context: read files from workdir to give some context
    context = None
    if cfg.workdir and os.path.isdir(cfg.workdir):
        try:
            # read a small snippet as context if present
            with open(os.path.join(cfg.workdir, "context.txt"), "r", encoding="utf-8") as f:
                context = f.read()
        except Exception:
            context = None

    # Load optional agent weights for fusion
    weights = load_agent_weights()
    # Call agents in parallel with timing
    import time
    results: Dict[str, str] = {}
    durations: Dict[str, float] = {}
    if simulate:
        # Generate lightweight simulated responses for all agents
        for a in agents:
            results[a.name] = f"{a.name}-simulated-response to: {prompt}"
            durations[a.name] = 0.01
    else:
        def _call_and_time(a: BaseAgent, p: str, ctx: str) -> str:
            t0 = time.perf_counter()
            resp = a.call(p, ctx)
            durations[a.name] = time.perf_counter() - t0
            return resp
        with ThreadPoolExecutor(max_workers=min(8, len(agents) or 1)) as ex:
            futures = {ex.submit(_call_and_time, a, prompt, context): a.name for a in agents}
            for fut in as_completed(futures):
                agent_name = futures[fut]
                try:
                    resp = fut.result()
                    results[agent_name] = resp
                except Exception as e:
                    results[agent_name] = f"[error: {str(e)}]"

    # Synthesize a cohesive answer from the results
    synthesis = synthesize_responses(results, weights)
    # Return a structured payload for both CLI and API consumers
    return {"per_agent": results, "synthesis": synthesis, "durations": durations}
