from __future__ import annotations
from typing import List
from reflective_agents.core.domain import DomainPack
from reflective_agents.core.models import AgentMessage, Heuristic, ToolCall
from reflective_agents.agents.planner import PlannerAgent
from reflective_agents.agents.executor import ExecutorAgent
from reflective_agents.agents.evaluator import EvaluatorAgent
from reflective_agents.agents.critic import CriticAgent
from reflective_agents.agents.reflector import ReflectorAgent

class MultiAgentOrchestrator:
    """Deterministic multi-agent runtime that can later be replaced by LangGraph."""
    def __init__(self):
        self.planner = PlannerAgent()
        self.executor = ExecutorAgent()
        self.evaluator = EvaluatorAgent()
        self.critic = CriticAgent()
        self.reflector = ReflectorAgent()

    def execute(self, task: str, domain_pack: DomainPack, heuristics: List[Heuristic]) -> dict:
        messages: list[AgentMessage] = []
        plan = self.planner.plan(task, heuristics)
        messages.append(AgentMessage(agent="PlannerAgent", content="Created execution plan.", metadata=plan))
        answer, trajectory, tool_calls = self.executor.execute(task, domain_pack, plan, heuristics)
        messages.append(AgentMessage(agent="ExecutorAgent", content="Executed domain tools and produced final answer.", metadata={"tool_call_count": len(tool_calls)}))
        evaluation = self.evaluator.evaluate(task, answer, domain_pack)
        messages.append(AgentMessage(agent="EvaluatorAgent", content="Evaluated answer quality.", metadata=evaluation.model_dump()))
        # Critic/reflection happens after AgentRun construction in engine.
        return {
            "plan": plan,
            "answer": answer,
            "trajectory": trajectory,
            "tool_calls": tool_calls,
            "evaluation": evaluation,
            "agent_messages": messages,
        }
