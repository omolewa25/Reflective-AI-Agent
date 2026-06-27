from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List

@dataclass
class LLMMessage:
    role: str
    content: str

@dataclass
class LLMResponse:
    text: str
    model: str = "echo"
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    raw: Dict[str, Any] | None = None

class BaseLLMProvider:
    name = "base"
    def complete(self, messages: list[LLMMessage] | str, **kwargs: Any) -> LLMResponse:
        raise NotImplementedError

class EchoProvider(BaseLLMProvider):
    name = "echo"
    def complete(self, messages: list[LLMMessage] | str, **kwargs: Any) -> LLMResponse:
        if isinstance(messages, str):
            text = messages
        else:
            text = messages[-1].content if messages else ""
        return LLMResponse(text=f"EchoProvider response: {text[:500]}", tokens_in=len(text.split()), tokens_out=min(50, len(text.split()) + 3))

class ProviderRegistry:
    def __init__(self):
        self.providers: dict[str, BaseLLMProvider] = {"echo": EchoProvider()}
    def register(self, provider: BaseLLMProvider):
        self.providers[provider.name] = provider
        return provider
    def get(self, name: str = "echo") -> BaseLLMProvider:
        return self.providers[name]
    def list(self) -> list[str]:
        return sorted(self.providers.keys())
