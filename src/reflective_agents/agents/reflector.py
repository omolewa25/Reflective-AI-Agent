from reflective_agents.core.models import AgentRun, Reflection

class ReflectorAgent:
    def reflect(self, run: AgentRun, critique: list[str]) -> Reflection:
        candidates = []
        if run.evaluation and not run.evaluation.success:
            candidates.append(f"For {run.domain} tasks like this, verify required domain fields before finalizing the response.")
            candidates.append("When evaluation score is low, retry with a checklist generated from the domain pack.")
        else:
            candidates.append(f"For successful {run.domain} tasks, preserve the sequence: retrieve heuristics, apply domain checks, then provide recommended next action.")
        if not run.tool_calls:
            candidates.append("Prefer explicit domain tools or checklists instead of relying only on free-form reasoning.")
        return Reflection(
            summary="Run analyzed and reusable lessons extracted.",
            candidate_heuristics=candidates,
            failure_points=critique,
            improvement_actions=["Improve domain seed heuristics", "Add more task-specific evaluators"] if critique else ["Reuse this strategy for similar tasks"],
        )
