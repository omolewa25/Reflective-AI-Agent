from reflective_agents.core.models import MemoryType

class HeuristicScorer:
    def score(self, text: str) -> tuple[float, MemoryType, list[str]]:
        words = text.split()
        score = 0.2
        tags = []
        if 8 <= len(words) <= 40:
            score += 0.25
            tags.append("specific")
        if any(w in text.lower() for w in ["always", "verify", "check", "before", "when"]):
            score += 0.25
            tags.append("actionable")
        if any(w in text.lower() for w in ["failure", "low", "missing", "retry"]):
            mem_type = MemoryType.FAILURE
            score += 0.15
            tags.append("failure-aware")
        elif any(w in text.lower() for w in ["sequence", "step", "before", "after"]):
            mem_type = MemoryType.PROCEDURAL
            score += 0.15
            tags.append("procedural")
        else:
            mem_type = MemoryType.SEMANTIC
        return min(score, 1.0), mem_type, tags
