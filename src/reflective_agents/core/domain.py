from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, List
from .models import DomainPackSpec, Evaluation

class DomainPack(ABC):
    @abstractmethod
    def spec(self) -> DomainPackSpec:
        raise NotImplementedError

    def system_prompt(self) -> str:
        s = self.spec()
        return f"You are a careful agent for the {s.name} domain. {s.description}"

    def tools(self) -> Dict[str, callable]:
        return {}

    def evaluate(self, task: str, final_answer: str) -> Evaluation:
        spec = self.spec()
        score = 0.5
        reasons: List[str] = []
        lower = final_answer.lower()
        if spec.evaluation_keywords:
            hits = sum(1 for k in spec.evaluation_keywords if k.lower() in lower)
            score = min(1.0, hits / max(1, len(spec.evaluation_keywords)))
            reasons.append(f"Matched {hits}/{len(spec.evaluation_keywords)} domain evaluation keywords.")
        if spec.required_fields:
            missing = [f for f in spec.required_fields if f.lower() not in lower]
            if missing:
                score = min(score, 0.65)
                reasons.append("Missing expected fields: " + ", ".join(missing))
        return Evaluation(success=score >= 0.65, score=score, reasons=reasons, metrics={"keyword_score": score})
