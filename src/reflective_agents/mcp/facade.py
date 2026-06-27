from reflective_agents.core.models import TaskRequest
from reflective_agents.core.engine import ReflectiveEngine

class ReflectiveMCPFacade:
    """MCP-ready facade. Wrap these methods as MCP tools in a real MCP server."""
    def __init__(self, engine: ReflectiveEngine):
        self.engine = engine

    def reflect(self, task: str, domain: str = "healthcare", tenant_id: str = "demo") -> dict:
        return self.engine.run(TaskRequest(task=task, domain=domain, tenant_id=tenant_id)).model_dump()

    def retrieve_memory(self, query: str, domain: str = "healthcare", tenant_id: str = "demo") -> list[dict]:
        return [h.model_dump() for h in self.engine.memory.search_heuristics(tenant_id, domain, query)]

    def list_domains(self) -> dict:
        return {k: v.spec().model_dump() for k, v in self.engine.domains.items()}
