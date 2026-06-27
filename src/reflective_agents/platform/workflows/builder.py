from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Callable
import yaml

@dataclass
class WorkflowStep:
    name: str
    action: str
    config: dict[str, Any] = field(default_factory=dict)

@dataclass
class WorkflowDefinition:
    name: str
    steps: list[WorkflowStep]
    @classmethod
    def from_yaml(cls, text: str) -> "WorkflowDefinition":
        data=yaml.safe_load(text)
        return cls(name=data.get("name", "workflow"), steps=[WorkflowStep(**s) for s in data.get("steps", [])])

class WorkflowRunner:
    def __init__(self, handlers: dict[str, Callable[[dict[str, Any], dict[str, Any]], Any]]):
        self.handlers=handlers
    def run(self, workflow: WorkflowDefinition, state: dict[str, Any] | None = None) -> dict[str, Any]:
        state = state or {}
        for step in workflow.steps:
            if step.action not in self.handlers: raise KeyError(f"Unknown workflow action: {step.action}")
            state[step.name]=self.handlers[step.action](state, step.config)
        return state
