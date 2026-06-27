from typing import Dict, List
from reflective_agents.core.models import Heuristic

class PlannerAgent:
    def plan(self, task: str, heuristics: List[Heuristic]) -> Dict:
        steps = ["Understand the task", "Apply relevant domain checks", "Use tools if available", "Produce structured answer"]
        if heuristics:
            steps.insert(1, "Apply retrieved heuristics before finalizing")
        return {"task": task, "steps": steps, "heuristics_used": [h.text for h in heuristics]}
