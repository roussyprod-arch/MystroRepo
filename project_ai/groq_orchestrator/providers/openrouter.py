from ..base_agent import BaseAgent
from ..normalization import normalize_response


class OpenRouterAgent(BaseAgent):
    def __init__(self, url: str):
        super().__init__("OpenRouter", url, "OPENROUTER_API_KEY")

    def _build_payloads(self, prompt: str, context: str) -> list:
        return [
            {"prompt": prompt, "context": context},
            {"text": prompt, "context": context},
        ]

    def call(self, prompt: str, context: str | None = None) -> str:
        context = context or ""
        payloads = self._build_payloads(prompt, context)
        last_err = None
        for payload in payloads:
            try:
                data = self._post(payload)
                return normalize_response(data)
            except Exception as e:
                last_err = e
                continue
        raise last_err if last_err else RuntimeError("OpenRouter: no valid response")
