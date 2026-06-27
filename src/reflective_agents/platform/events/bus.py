from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable
from uuid import uuid4

@dataclass
class Event:
    type: str
    payload: dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)

class EventBus:
    def __init__(self):
        self.events: list[Event] = []
        self.handlers: dict[str, list[Callable[[Event], None]]] = {}
    def publish(self, event_type: str, **payload: Any) -> Event:
        ev = Event(event_type, payload)
        self.events.append(ev)
        for handler in self.handlers.get(event_type, []) + self.handlers.get("*", []):
            handler(ev)
        return ev
    def subscribe(self, event_type: str, handler: Callable[[Event], None]) -> None:
        self.handlers.setdefault(event_type, []).append(handler)
    def recent(self, limit: int = 50) -> list[Event]:
        return self.events[-limit:]

event_bus = EventBus()
