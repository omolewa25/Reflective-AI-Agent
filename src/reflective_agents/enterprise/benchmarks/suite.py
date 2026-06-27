from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Iterable, List
from reflective_agents.core.models import TaskRequest

@dataclass
class BenchmarkCase:
    name: str
    task: str
    domain: str = "generic"
    expected_keywords: List[str] = field(default_factory=list)

@dataclass
class BenchmarkResult:
    name: str
    score: float
    success: bool
    answer: str

class BenchmarkSuite:
    def __init__(self, name: str, cases: Iterable[BenchmarkCase]):
        self.name = name
        self.cases = list(cases)
    def run(self, runner: Callable[[TaskRequest], object]) -> dict:
        results: list[BenchmarkResult] = []
        for case in self.cases:
            run = runner(TaskRequest(task=case.task, domain=case.domain))
            answer = getattr(run, "final_answer", "")
            score = sum(1 for k in case.expected_keywords if k.lower() in answer.lower()) / max(1, len(case.expected_keywords))
            results.append(BenchmarkResult(case.name, score, score >= 0.5, answer))
        return {"suite": self.name, "count": len(results), "average_score": sum(r.score for r in results)/max(1,len(results)), "results": results}

def built_in_suites() -> list[str]:
    return ["gaia-lite", "hotpotqa-lite", "swebench-lite", "humaneval-lite", "agentbench-lite", "domain-pack-smoke"]
