import json
import requests


class BaseAgent:
    def __init__(self, name: str, url: str, api_key_env: str):
        self.name = name
        self.url = url
        self.api_key_env = api_key_env

    @property
    def headers(self):
        # API keys should be provided via environment variables, not in code
        import os

        key = os.environ.get(self.api_key_env, "")
        if key:
            return {"Authorization": f"Bearer {key}"}
        return {}

    def _post(self, payload: dict) -> dict:
        resp = requests.post(self.url, json=payload, headers=self.headers, timeout=60)
        resp.raise_for_status()
        try:
            return resp.json()
        except ValueError:
            return {"response": resp.text}

    def call(self, prompt: str, context: str | None = None) -> str:
        raise NotImplementedError
