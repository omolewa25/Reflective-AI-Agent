from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class CostEvent:
    provider: str
    model: str
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    latency_ms: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)

class CostTracker:
    def __init__(self): self.events: list[CostEvent] = []
    def record(self, event: CostEvent): self.events.append(event); return event
    def summary(self) -> dict:
        return {
            "calls": len(self.events),
            "tokens_in": sum(e.tokens_in for e in self.events),
            "tokens_out": sum(e.tokens_out for e in self.events),
            "cost_usd": round(sum(e.cost_usd for e in self.events), 6),
            "avg_latency_ms": sum(e.latency_ms for e in self.events) / max(1, len(self.events)),
        }
