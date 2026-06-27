from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from time import perf_counter
from typing import Any, Dict, List
from contextlib import contextmanager

@dataclass
class Span:
    name: str
    start_time: datetime = field(default_factory=datetime.utcnow)
    duration_ms: float = 0.0
    attributes: Dict[str, Any] = field(default_factory=dict)

@dataclass
class MetricPoint:
    name: str
    value: float
    attributes: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)

class Telemetry:
    """Small in-process observability adapter; production adapters can export to OpenTelemetry."""
    def __init__(self):
        self.spans: List[Span] = []
        self.metrics: List[MetricPoint] = []
    @contextmanager
    def trace(self, name: str, **attributes: Any):
        start = perf_counter()
        span = Span(name=name, attributes=attributes)
        try:
            yield span
        finally:
            span.duration_ms = (perf_counter() - start) * 1000
            self.spans.append(span)
    def record_metric(self, name: str, value: float, **attributes: Any) -> MetricPoint:
        point = MetricPoint(name=name, value=value, attributes=attributes)
        self.metrics.append(point)
        return point
    def summary(self) -> dict:
        return {
            "spans": len(self.spans),
            "metrics": len(self.metrics),
            "latest_spans": self.spans[-20:],
            "latest_metrics": self.metrics[-20:],
        }
