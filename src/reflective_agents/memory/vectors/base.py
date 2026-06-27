from __future__ import annotations
from dataclasses import dataclass, field
from math import sqrt
from typing import Any

@dataclass
class VectorRecord:
    id: str
    text: str
    vector: list[float]
    metadata: dict[str, Any] = field(default_factory=dict)

def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x*y for x,y in zip(a,b))
    na = sqrt(sum(x*x for x in a)); nb = sqrt(sum(y*y for y in b))
    return dot / (na*nb) if na and nb else 0.0

class VectorStore:
    name = "base"
    def upsert(self, records: list[VectorRecord]) -> None:
        raise NotImplementedError
    def search(self, vector: list[float], top_k: int = 5, filters: dict[str, Any] | None = None) -> list[tuple[VectorRecord, float]]:
        raise NotImplementedError

class InMemoryVectorStore(VectorStore):
    name = "in-memory"
    def __init__(self):
        self.records: dict[str, VectorRecord] = {}
    def upsert(self, records: list[VectorRecord]) -> None:
        for r in records: self.records[r.id] = r
    def search(self, vector: list[float], top_k: int = 5, filters: dict[str, Any] | None = None) -> list[tuple[VectorRecord, float]]:
        rows=[]
        for r in self.records.values():
            if filters and any(r.metadata.get(k) != v for k,v in filters.items()):
                continue
            rows.append((r, cosine_similarity(vector, r.vector)))
        return sorted(rows, key=lambda x:x[1], reverse=True)[:top_k]
