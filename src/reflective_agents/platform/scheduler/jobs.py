from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable

@dataclass
class ScheduledJob:
    name: str
    action: str
    cron: str = "manual"
    enabled: bool = True
    last_run_at: datetime | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

class InProcessScheduler:
    def __init__(self): self.jobs: dict[str, ScheduledJob] = {}; self.handlers: dict[str, Callable[[ScheduledJob], Any]] = {}
    def register_handler(self, action: str, handler: Callable[[ScheduledJob], Any]): self.handlers[action]=handler
    def add_job(self, job: ScheduledJob): self.jobs[job.name]=job; return job
    def run_now(self, name: str):
        job=self.jobs[name]
        result=self.handlers[job.action](job)
        job.last_run_at=datetime.utcnow()
        return result
    def list_jobs(self): return list(self.jobs.values())
