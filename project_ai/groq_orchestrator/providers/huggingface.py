from ..base_agent import BaseAgent
from ..normalization import normalize_response


class HuggingFaceAgent(BaseAgent):
    def __init__(self, url: str):
        super().__init__("HuggingFace", url, "HUGGINGFACE_API_KEY")

    def _build_payloads(self, prompt: str) -> list:
        return [
            {"inputs": prompt},
            {"prompt": prompt},
        ]

    def call(self, prompt: str, context: str | None = None) -> str:
        payloads = self._build_payloads(prompt)
        last_err = None
        for payload in payloads:
            try:
                data = self._post(payload)
                return normalize_response(data)
            except Exception as e:
                last_err = e
                continue
        raise last_err if last_err else RuntimeError("HuggingFace: no valid response")
