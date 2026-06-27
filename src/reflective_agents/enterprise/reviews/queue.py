from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal
from uuid import uuid4

@dataclass
class ReviewItem:
    text: str
    tenant_id: str = "demo"
    domain: str = "generic"
    id: str = field(default_factory=lambda: str(uuid4()))
    status: Literal["pending","approved","rejected","merged","promoted"] = "pending"
    reviewer: str | None = None
    notes: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)

class HumanReviewQueue:
    def __init__(self): self.items: dict[str, ReviewItem] = {}
    def submit(self, item: ReviewItem) -> ReviewItem:
        self.items[item.id] = item; return item
    def list(self, status: str | None = None) -> list[ReviewItem]:
        return [i for i in self.items.values() if status is None or i.status == status]
    def decide(self, item_id: str, status: str, reviewer: str = "system", notes: str = "") -> ReviewItem:
        item = self.items[item_id]
        item.status = status; item.reviewer = reviewer; item.notes = notes
        return item
