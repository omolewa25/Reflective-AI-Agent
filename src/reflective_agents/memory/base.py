from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Optional
from reflective_agents.core.models import AgentRun, Heuristic, MemoryType, MemoryNode, MemoryEdge, GraphTrace

class MemoryStore(ABC):
    @abstractmethod
    def save_run(self, run: AgentRun) -> AgentRun:
        raise NotImplementedError

    @abstractmethod
    def get_run(self, run_id: str, tenant_id: str) -> Optional[AgentRun]:
        raise NotImplementedError

    @abstractmethod
    def list_runs(self, tenant_id: str, limit: int = 50) -> List[AgentRun]:
        raise NotImplementedError

    @abstractmethod
    def save_heuristic(self, heuristic: Heuristic) -> Heuristic:
        raise NotImplementedError

    @abstractmethod
    def search_heuristics(self, tenant_id: str, domain: str, query: str, top_k: int = 5, memory_type: MemoryType | None = None) -> List[Heuristic]:
        raise NotImplementedError

    @abstractmethod
    def list_heuristics(self, tenant_id: str, domain: str | None = None) -> List[Heuristic]:
        raise NotImplementedError

class GraphMemoryStore(ABC):
    @abstractmethod
    def add_node(self, node: MemoryNode) -> MemoryNode:
        raise NotImplementedError

    @abstractmethod
    def add_edge(self, edge: MemoryEdge) -> MemoryEdge:
        raise NotImplementedError

    @abstractmethod
    def neighbors(self, tenant_id: str, node_id: str, depth: int = 1) -> GraphTrace:
        raise NotImplementedError

    @abstractmethod
    def search_nodes(self, tenant_id: str, domain: str, query: str, limit: int = 10) -> List[MemoryNode]:
        raise NotImplementedError
