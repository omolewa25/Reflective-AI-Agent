from __future__ import annotations
from typing import Any
from reflective_agents.core.models import MemoryNode, MemoryEdge, GraphTrace

class GraphStore:
    name = "base"
    def add_node(self, node: MemoryNode) -> MemoryNode: raise NotImplementedError
    def add_edge(self, edge: MemoryEdge) -> MemoryEdge: raise NotImplementedError
    def neighbors(self, tenant_id: str, node_id: str, depth: int = 1) -> GraphTrace: raise NotImplementedError
    def search_nodes(self, tenant_id: str, domain: str, query: str, limit: int = 10) -> list[MemoryNode]: raise NotImplementedError

class InMemoryGraphStore(GraphStore):
    name = "in-memory"
    def __init__(self):
        self.nodes: dict[str, dict[str, MemoryNode]] = {}
        self.edges: dict[str, dict[str, MemoryEdge]] = {}
    def add_node(self, node: MemoryNode) -> MemoryNode:
        self.nodes.setdefault(node.tenant_id, {})[node.id] = node
        return node
    def add_edge(self, edge: MemoryEdge) -> MemoryEdge:
        self.edges.setdefault(edge.tenant_id, {})[edge.id] = edge
        return edge
    def search_nodes(self, tenant_id: str, domain: str, query: str, limit: int = 10) -> list[MemoryNode]:
        q = query.lower()
        return [n for n in self.nodes.get(tenant_id, {}).values() if n.domain == domain and (q in n.label.lower() or q in n.kind.lower())][:limit]
    def neighbors(self, tenant_id: str, node_id: str, depth: int = 1) -> GraphTrace:
        seen={node_id}; frontier={node_id}; out_edges=[]
        for _ in range(max(1, depth)):
            nxt=set()
            for e in self.edges.get(tenant_id, {}).values():
                if e.source_id in frontier or e.target_id in frontier:
                    out_edges.append(e); nxt.add(e.source_id); nxt.add(e.target_id)
            frontier=nxt-seen; seen |= nxt
        nodes=[self.nodes.get(tenant_id, {}).get(i) for i in seen]
        return GraphTrace(nodes=[n for n in nodes if n], edges=out_edges)
