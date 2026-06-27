from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Optional, Protocol

@dataclass
class PluginMetadata:
    name: str
    version: str = "0.1.0"
    description: str = ""
    author: str = ""
    tags: List[str] = field(default_factory=list)

class ReflectivePlugin(ABC):
    metadata: PluginMetadata

    def setup(self, context: Dict[str, Any] | None = None) -> None:
        return None

class MemoryPlugin(ReflectivePlugin):
    @abstractmethod
    def save(self, record: Any) -> Any: ...
    @abstractmethod
    def search(self, query: str, **kwargs: Any) -> list[Any]: ...

class ReflectionPlugin(ReflectivePlugin):
    @abstractmethod
    def reflect(self, run: Any, **kwargs: Any) -> Any: ...

class EvaluationPlugin(ReflectivePlugin):
    @abstractmethod
    def evaluate(self, task: str, answer: str, **kwargs: Any) -> Any: ...

class RetrieverPlugin(ReflectivePlugin):
    @abstractmethod
    def retrieve(self, query: str, top_k: int = 5, **kwargs: Any) -> list[Any]: ...

class EmbeddingPlugin(ReflectivePlugin):
    @abstractmethod
    def embed(self, text: str) -> list[float]: ...

class StoragePlugin(ReflectivePlugin):
    @abstractmethod
    def put(self, key: str, value: Any) -> None: ...
    @abstractmethod
    def get(self, key: str) -> Any: ...

class LLMProviderPlugin(ReflectivePlugin):
    @abstractmethod
    def complete(self, prompt: str, **kwargs: Any) -> str: ...

class ToolPlugin(ReflectivePlugin):
    @abstractmethod
    def call(self, **kwargs: Any) -> Any: ...

class LearningStrategyPlugin(ReflectivePlugin):
    @abstractmethod
    def reflect(self, run: Any) -> Any: ...
    @abstractmethod
    def score(self, heuristic: str) -> float: ...
    @abstractmethod
    def consolidate(self, memory: Any) -> Any: ...
    @abstractmethod
    def retrieve(self, task: str, memory: Any, top_k: int = 5) -> list[Any]: ...

class PluginRegistry:
    def __init__(self):
        self._plugins: dict[str, ReflectivePlugin] = {}

    def register(self, plugin: ReflectivePlugin) -> ReflectivePlugin:
        self._plugins[plugin.metadata.name] = plugin
        return plugin

    def get(self, name: str) -> ReflectivePlugin:
        if name not in self._plugins:
            raise KeyError(f"Plugin not registered: {name}")
        return self._plugins[name]

    def list(self) -> list[PluginMetadata]:
        return [p.metadata for p in self._plugins.values()]

    def by_tag(self, tag: str) -> list[ReflectivePlugin]:
        return [p for p in self._plugins.values() if tag in p.metadata.tags]
