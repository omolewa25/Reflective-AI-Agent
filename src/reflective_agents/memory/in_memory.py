from __future__ import annotations
from collections import defaultdict, deque
from typing import Dict, List, Optional
from reflective_agents.core.models import AgentRun, Heuristic, MemoryType, MemoryNode, MemoryEdge, GraphTrace
from .base import MemoryStore, GraphMemoryStore

def _score(query: str, text: str) -> float:
    q = set(query.lower().split())
    t = set(text.lower().split())
    if not q:
        return 0.0
    return len(q & t) / len(q)

class InMemoryMemoryStore(MemoryStore, GraphMemoryStore):
    def __init__(self):
        self.runs: Dict[str, Dict[str, AgentRun]] = defaultdict(dict)
        self.heuristics: Dict[str, List[Heuristic]] = defaultdict(list)
        self.nodes: Dict[str, Dict[str, MemoryNode]] = defaultdict(dict)
        self.edges: Dict[str, Dict[str, MemoryEdge]] = defaultdict(dict)

    def save_run(self, run: AgentRun) -> AgentRun:
        self.runs[run.tenant_id][run.id] = run
        return run

    def get_run(self, run_id: str, tenant_id: str) -> Optional[AgentRun]:
        return self.runs[tenant_id].get(run_id)

    def list_runs(self, tenant_id: str, limit: int = 50) -> List[AgentRun]:
        return list(self.runs[tenant_id].values())[-limit:]

    def save_heuristic(self, heuristic: Heuristic) -> Heuristic:
        existing = [h for h in self.heuristics[heuristic.tenant_id] if h.domain == heuristic.domain and h.text.lower() == heuristic.text.lower()]
        if existing:
            base = existing[-1]
            heuristic.parent_id = base.id
            heuristic.version = base.version + 1
        self.heuristics[heuristic.tenant_id].append(heuristic)
        node = MemoryNode(
            id=f"heuristic:{heuristic.id}",
            tenant_id=heuristic.tenant_id,
            domain=heuristic.domain,
            kind="heuristic",
            label=heuristic.text[:120],
            properties=heuristic.model_dump(mode="json"),
        )
        self.add_node(node)
        if heuristic.source_run_id:
            run_node_id = f"run:{heuristic.source_run_id}"
            if run_node_id in self.nodes[heuristic.tenant_id]:
                self.add_edge(MemoryEdge(
                    tenant_id=heuristic.tenant_id,
                    domain=heuristic.domain,
                    source_id=run_node_id,
                    target_id=node.id,
                    relationship="GENERATED_HEURISTIC",
                    weight=heuristic.quality_score or 0.5,
                ))
        return heuristic

    def search_heuristics(self, tenant_id: str, domain: str, query: str, top_k: int = 5, memory_type: MemoryType | None = None) -> List[Heuristic]:
        candidates = [h for h in self.heuristics[tenant_id] if h.domain in (domain, "generic")]
        if memory_type:
            candidates = [h for h in candidates if h.memory_type == memory_type]
        ranked = sorted(candidates, key=lambda h: (_score(query, h.text) + h.quality_score + h.usefulness_score), reverse=True)
        return ranked[:top_k]

    def list_heuristics(self, tenant_id: str, domain: str | None = None) -> List[Heuristic]:
        items = self.heuristics[tenant_id]
        if domain:
            items = [h for h in items if h.domain == domain]
        return items

    def add_node(self, node: MemoryNode) -> MemoryNode:
        self.nodes[node.tenant_id][node.id] = node
        return node

    def add_edge(self, edge: MemoryEdge) -> MemoryEdge:
        self.edges[edge.tenant_id][edge.id] = edge
        return edge

    def neighbors(self, tenant_id: str, node_id: str, depth: int = 1) -> GraphTrace:
        seen_nodes = set([node_id])
        seen_edges = set()
        q = deque([(node_id, 0)])
        while q:
            current, level = q.popleft()
            if level >= depth:
                continue
            for edge in self.edges[tenant_id].values():
                if edge.source_id == current or edge.target_id == current:
                    seen_edges.add(edge.id)
                    other = edge.target_id if edge.source_id == current else edge.source_id
                    if other not in seen_nodes:
                        seen_nodes.add(other)
                        q.append((other, level + 1))
        return GraphTrace(
            nodes=[self.nodes[tenant_id][n] for n in seen_nodes if n in self.nodes[tenant_id]],
            edges=[self.edges[tenant_id][e] for e in seen_edges if e in self.edges[tenant_id]],
        )

    def search_nodes(self, tenant_id: str, domain: str, query: str, limit: int = 10) -> List[MemoryNode]:
        candidates = [n for n in self.nodes[tenant_id].values() if n.domain in (domain, "generic")]
        ranked = sorted(candidates, key=lambda n: _score(query, n.label + " " + str(n.properties)), reverse=True)
        return ranked[:limit]
