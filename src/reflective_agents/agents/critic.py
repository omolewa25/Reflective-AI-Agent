from reflective_agents.core.models import AgentRun

class CriticAgent:
    def critique(self, run: AgentRun) -> list[str]:
        issues = []
        if not run.final_answer.strip():
            issues.append("Final answer was empty.")
        if run.evaluation and not run.evaluation.success:
            issues.append("Evaluation did not meet success threshold.")
        if not run.retrieved_heuristics:
            issues.append("No relevant heuristics were retrieved; seed or learn more domain memory.")
        return issues
