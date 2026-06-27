from __future__ import annotations
from typing import Dict
from reflective_agents.agents import PlannerAgent, ExecutorAgent, EvaluatorAgent, CriticAgent, ReflectorAgent, MultiAgentOrchestrator
from reflective_agents.core.domain import DomainPack
from reflective_agents.core.models import AgentRun, Heuristic, TaskRequest, MemoryNode, MemoryEdge, GraphTrace
from reflective_agents.core.scoring import HeuristicScorer
from reflective_agents.memory.base import MemoryStore

class ReflectiveEngine:
    def __init__(self, memory: MemoryStore, domains: Dict[str, DomainPack]):
        self.memory = memory
        self.domains = domains
        self.planner = PlannerAgent()
        self.executor = ExecutorAgent()
        self.evaluator = EvaluatorAgent()
        self.critic = CriticAgent()
        self.reflector = ReflectorAgent()
        self.orchestrator = MultiAgentOrchestrator()
        self.scorer = HeuristicScorer()
        self._seeded: set[tuple[str, str]] = set()

    def seed_domain(self, tenant_id: str, domain_name: str):
        key = (tenant_id, domain_name)
        if key in self._seeded:
            return
        pack = self.domains[domain_name]
        domain_node = self.memory.add_node(MemoryNode(tenant_id=tenant_id, domain=domain_name, kind="domain", label=domain_name, properties=pack.spec().model_dump())) if hasattr(self.memory, "add_node") else None
        for text in pack.spec().seed_heuristics:
            q, mem_type, tags = self.scorer.score(text)
            saved = self.memory.save_heuristic(Heuristic(tenant_id=tenant_id, domain=domain_name, text=text, quality_score=q, memory_type=mem_type, tags=tags))
            if domain_node and hasattr(self.memory, "add_edge"):
                self.memory.add_edge(MemoryEdge(tenant_id=tenant_id, domain=domain_name, source_id=domain_node.id, target_id=f"heuristic:{saved.id}", relationship="HAS_SEED_HEURISTIC", weight=q))
        self._seeded.add(key)

    def run(self, request: TaskRequest) -> AgentRun:
        if request.domain not in self.domains:
            raise ValueError(f"Unknown domain '{request.domain}'. Available: {list(self.domains)}")
        self.seed_domain(request.tenant_id, request.domain)
        pack = self.domains[request.domain]
        run = self._attempt(request, pack, attempt=1)
        critique = self.critic.critique(run)
        run.reflection = self.reflector.reflect(run, critique)
        if run.evaluation and not run.evaluation.success and request.max_retries > 0:
            retry = self._attempt(request, pack, attempt=2, prior_run=run)
            retry_critique = self.critic.critique(retry)
            retry.reflection = self.reflector.reflect(retry, retry_critique)
            if retry.evaluation and (not run.evaluation or retry.evaluation.score >= run.evaluation.score):
                run = retry
        self.memory.save_run(run)
        self._learn_from_run(run)
        return run

    def _attempt(self, request: TaskRequest, pack: DomainPack, attempt: int, prior_run: AgentRun | None = None) -> AgentRun:
        heuristics = self.memory.search_heuristics(request.tenant_id, request.domain, request.task, top_k=5)
        if prior_run and prior_run.reflection:
            heuristics.extend([Heuristic(tenant_id=request.tenant_id, domain=request.domain, text=h, tags=["self-healing-retry"]) for h in prior_run.reflection.candidate_heuristics])
        if request.use_multi_agent:
            result = self.orchestrator.execute(request.task, pack, heuristics)
            answer = result["answer"]
            trajectory = result["trajectory"]
            tool_calls = result["tool_calls"]
            evaluation = result["evaluation"]
            agent_messages = result["agent_messages"]
        else:
            plan = self.planner.plan(request.task, heuristics)
            answer, trajectory, tool_calls = self.executor.execute(request.task, pack, plan, heuristics)
            evaluation = self.evaluator.evaluate(request.task, answer, pack)
            agent_messages = []
        run = AgentRun(
            tenant_id=request.tenant_id,
            domain=request.domain,
            task=request.task,
            retrieved_heuristics=heuristics,
            trajectory=trajectory,
            tool_calls=tool_calls,
            agent_messages=agent_messages,
            final_answer=answer,
            evaluation=evaluation,
            attempts=attempt,
        )
        self._write_run_graph(run)
        self.memory.save_run(run)
        return run

    def _write_run_graph(self, run: AgentRun):
        if not hasattr(self.memory, "add_node"):
            return
        run_node = self.memory.add_node(MemoryNode(id=f"run:{run.id}", tenant_id=run.tenant_id, domain=run.domain, kind="run", label=run.task[:120], properties={"score": run.evaluation.score if run.evaluation else None, "attempts": run.attempts}))
        task_node = self.memory.add_node(MemoryNode(id=f"task:{run.id}", tenant_id=run.tenant_id, domain=run.domain, kind="task", label=run.task[:120], properties={"task": run.task}))
        self.memory.add_edge(MemoryEdge(tenant_id=run.tenant_id, domain=run.domain, source_id=task_node.id, target_id=run_node.id, relationship="EXECUTED_AS"))
        for h in run.retrieved_heuristics:
            hid = f"heuristic:{h.id}"
            if hasattr(self.memory, "nodes") and hid not in self.memory.nodes[run.tenant_id]:
                self.memory.add_node(MemoryNode(id=hid, tenant_id=run.tenant_id, domain=h.domain, kind="heuristic", label=h.text[:120], properties=h.model_dump(mode="json")))
            self.memory.add_edge(MemoryEdge(tenant_id=run.tenant_id, domain=run.domain, source_id=hid, target_id=run_node.id, relationship="USED_BY_RUN", weight=h.quality_score or 0.5))
        run.graph_trace = self.memory.neighbors(run.tenant_id, run_node.id, depth=1) if hasattr(self.memory, "neighbors") else GraphTrace()

    def _learn_from_run(self, run: AgentRun):
        if not run.reflection:
            return
        for text in run.reflection.candidate_heuristics:
            quality, mem_type, tags = self.scorer.score(text)
            if quality >= 0.55:
                saved = self.memory.save_heuristic(Heuristic(
                    tenant_id=run.tenant_id,
                    domain=run.domain,
                    text=text,
                    source_run_id=run.id,
                    quality_score=quality,
                    memory_type=mem_type,
                    tags=tags,
                ))
                if hasattr(self.memory, "add_edge"):
                    self.memory.add_edge(MemoryEdge(tenant_id=run.tenant_id, domain=run.domain, source_id=f"run:{run.id}", target_id=f"heuristic:{saved.id}", relationship="LEARNED", weight=quality))
