from __future__ import annotations

from typing import Protocol
from openai import OpenAI

from secure_playground.app.config import get_settings
from secure_playground.app.models import ProviderName


class LLMClient(Protocol):
    def generate(self, prompt: str, system_prompt: str) -> str:
        ...


class OpenAICompatibleClient:
    def __init__(self, base_url: str | None, api_key: str, model: str) -> None:
        self.model = model
        self.client = OpenAI(base_url=base_url, api_key=api_key)

    def generate(self, prompt: str, system_prompt: str) -> str:
        res = self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
        )
        return res.output_text


class StubClient:
    def generate(self, prompt: str, system_prompt: str) -> str:
        return (
            "[stubbed-llm] "
            "No provider key configured. This is a deterministic local simulation response."
        )


def make_client(provider: ProviderName, runtime_api_key: str | None = None) -> LLMClient:
    s = get_settings()

    if provider == ProviderName.openai:
        key = runtime_api_key or s.openai_api_key
        if not key:
            return StubClient()
        return OpenAICompatibleClient(base_url=None, api_key=key, model=s.openai_model)

    if provider == ProviderName.featherless:
        key = runtime_api_key or s.featherless_api_key
        if not key:
            return StubClient()
        return OpenAICompatibleClient(
            base_url="https://api.featherless.ai/v1",
            api_key=key,
            model=s.featherless_model,
        )

    key = runtime_api_key or "ollama"
    return OpenAICompatibleClient(base_url=s.ollama_base_url, api_key=key, model=s.ollama_model)
