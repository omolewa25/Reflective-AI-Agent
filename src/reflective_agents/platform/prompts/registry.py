from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from difflib import unified_diff
from typing import Any

@dataclass
class PromptTemplate:
    name: str
    template: str
    version: int = 1
    metrics: dict[str, float] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)

class PromptRegistry:
    def __init__(self):
        self.prompts: dict[str, list[PromptTemplate]] = {}
    def add(self, name: str, template: str, metrics: dict[str, float] | None = None) -> PromptTemplate:
        version = len(self.prompts.get(name, [])) + 1
        p = PromptTemplate(name=name, template=template, version=version, metrics=metrics or {})
        self.prompts.setdefault(name, []).append(p)
        return p
    def latest(self, name: str) -> PromptTemplate:
        return self.prompts[name][-1]
    def history(self, name: str) -> list[PromptTemplate]:
        return self.prompts.get(name, [])
    def diff(self, name: str, v1: int, v2: int) -> str:
        a = self.prompts[name][v1-1].template.splitlines()
        b = self.prompts[name][v2-1].template.splitlines()
        return "\n".join(unified_diff(a,b,fromfile=f"{name}@v{v1}",tofile=f"{name}@v{v2}", lineterm=""))
