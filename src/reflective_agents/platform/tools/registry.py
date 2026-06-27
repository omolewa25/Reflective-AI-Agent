from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Callable
import time

@dataclass
class ToolDefinition:
    name: str
    func: Callable[..., Any]
    description: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
    calls: int = 0
    failures: int = 0
    total_latency_ms: float = 0.0

    def call(self, **kwargs: Any) -> Any:
        start=time.time(); self.calls += 1
        try:
            return self.func(**kwargs)
        except Exception:
            self.failures += 1
            raise
        finally:
            self.total_latency_ms += (time.time()-start)*1000

class ToolRegistry:
    def __init__(self): self.tools: dict[str, ToolDefinition] = {}
    def register(self, definition: ToolDefinition): self.tools[definition.name]=definition; return definition
    def get(self, name: str) -> ToolDefinition: return self.tools[name]
    def list(self) -> list[dict[str, Any]]:
        return [{"name":t.name,"description":t.description,"calls":t.calls,"failures":t.failures,"avg_latency_ms":t.total_latency_ms/max(1,t.calls)} for t in self.tools.values()]

def tool(name: str | None = None, description: str = ""):
    def deco(fn: Callable[..., Any]):
        fn._reflective_tool = ToolDefinition(name=name or fn.__name__, func=fn, description=description)
        return fn
    return deco
