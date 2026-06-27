from __future__ import annotations
from reflective_agents.platform.plugins.base import LearningStrategyPlugin, PluginMetadata

class ERLLearningStrategy(LearningStrategyPlugin):
    metadata = PluginMetadata(name="erl", description="Experiential Reflective Learning strategy")
    def reflect(self, run): return getattr(run, "reflection", None)
    def score(self, heuristic: str) -> float: return min(1.0, max(0.1, len(heuristic.split()) / 25))
    def consolidate(self, memory): return memory
    def retrieve(self, task: str, memory, top_k: int = 5): return memory.search_heuristics("demo", "generic", task, top_k) if hasattr(memory, "search_heuristics") else []

class ReflexionStrategy(ERLLearningStrategy):
    metadata = PluginMetadata(name="reflexion", description="Retry-oriented self-reflection strategy")

class HumanFeedbackStrategy(ERLLearningStrategy):
    metadata = PluginMetadata(name="human_feedback", description="Learns primarily from human edits and approvals")

class ReinforcementStyleStrategy(ERLLearningStrategy):
    metadata = PluginMetadata(name="reinforcement_style", description="Uses reward metrics to prioritize memory updates")

class CaseBasedReasoningStrategy(ERLLearningStrategy):
    metadata = PluginMetadata(name="case_based_reasoning", description="Retrieves similar episodes and adapts their lessons")
