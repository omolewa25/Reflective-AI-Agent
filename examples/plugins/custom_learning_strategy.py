from reflective_agents.platform.plugins import LearningStrategyPlugin, PluginMetadata

class ConservativeLearningStrategy(LearningStrategyPlugin):
    metadata = PluginMetadata(name="conservative-learning", description="Only stores highly specific heuristics.")
    def reflect(self, run):
        return run.reflection
    def score(self, heuristic: str) -> float:
        score = 0.4
        if "always" in heuristic.lower() or "verify" in heuristic.lower(): score += 0.2
        if len(heuristic.split()) >= 10: score += 0.2
        return min(score, 1.0)
    def consolidate(self, memory):
        return memory
    def retrieve(self, task: str, memory, top_k: int = 5):
        return memory.search_heuristics("demo", "healthcare", task, top_k=top_k)
