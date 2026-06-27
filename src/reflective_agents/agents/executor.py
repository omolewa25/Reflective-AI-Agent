from typing import Dict, List
from reflective_agents.core.domain import DomainPack
from reflective_agents.core.models import Heuristic, ToolCall

class ExecutorAgent:
    def execute(self, task: str, domain_pack: DomainPack, plan: Dict, heuristics: List[Heuristic]) -> tuple[str, list[dict], list[ToolCall]]:
        trajectory = [{"event": "plan_created", "plan": plan}]
        tools = domain_pack.tools()
        tool_calls: list[ToolCall] = []
        checks = []
        for name, tool in tools.items():
            if name.startswith("check_"):
                output = tool({"task": task})
                tool_calls.append(ToolCall(name=name, input={"task": task}, output=output))
                checks.append(output)
        heuristic_text = "\n".join(f"- {h.text}" for h in heuristics) or "- No prior heuristics found."
        answer = (
            f"Domain: {domain_pack.spec().name}\n"
            f"Task reviewed: {task}\n\n"
            f"Relevant heuristics applied:\n{heuristic_text}\n\n"
            f"Findings:\n"
        )
        if checks:
            for c in checks:
                answer += f"- {c.get('summary', c)}\n"
        else:
            answer += "- Completed task using generic reasoning.\n"
        answer += "\nRecommended next action: verify critical facts with a human reviewer before production use."
        trajectory.append({"event": "executor_finished", "answer_preview": answer[:200]})
        return answer, trajectory, tool_calls
