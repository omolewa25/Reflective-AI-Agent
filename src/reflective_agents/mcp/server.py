from __future__ import annotations
import json
from typing import Any, Dict
from reflective_agents.core.models import TaskRequest
from reflective_agents.core.engine import ReflectiveEngine

class ReflectiveMCPServer:
    """Small JSON-RPC style MCP-compatible transport shim.

    This keeps the project dependency-light. In production, map these methods to
    the official MCP Python SDK server primitives.
    """
    def __init__(self, engine: ReflectiveEngine):
        self.engine = engine

    def list_tools(self) -> list[dict[str, Any]]:
        return [
            {"name": "reflective.run", "description": "Run a task through the self-improving agent pipeline."},
            {"name": "reflective.search_memory", "description": "Search learned heuristics for a tenant and domain."},
            {"name": "reflective.list_domains", "description": "List registered domain packs."},
            {"name": "reflective.graph_search", "description": "Search graph memory nodes."},
        ]

    def call_tool(self, name: str, arguments: Dict[str, Any]) -> Any:
        if name == "reflective.run":
            return self.engine.run(TaskRequest(**arguments)).model_dump(mode="json")
        if name == "reflective.search_memory":
            tenant_id = arguments.get("tenant_id", "demo")
            domain = arguments.get("domain", "healthcare")
            query = arguments.get("query", "")
            top_k = int(arguments.get("top_k", 5))
            return [h.model_dump(mode="json") for h in self.engine.memory.search_heuristics(tenant_id, domain, query, top_k)]
        if name == "reflective.list_domains":
            return {k: v.spec().model_dump(mode="json") for k, v in self.engine.domains.items()}
        if name == "reflective.graph_search":
            tenant_id = arguments.get("tenant_id", "demo")
            domain = arguments.get("domain", "healthcare")
            query = arguments.get("query", "")
            limit = int(arguments.get("limit", 10))
            if not hasattr(self.engine.memory, "search_nodes"):
                return []
            return [n.model_dump(mode="json") for n in self.engine.memory.search_nodes(tenant_id, domain, query, limit)]
        raise ValueError(f"Unknown MCP tool: {name}")

    def handle_json_rpc(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        request_id = payload.get("id")
        method = payload.get("method")
        params = payload.get("params", {})
        try:
            if method == "tools/list":
                result = {"tools": self.list_tools()}
            elif method == "tools/call":
                result = self.call_tool(params["name"], params.get("arguments", {}))
            else:
                raise ValueError(f"Unsupported method: {method}")
            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32000, "message": str(exc)}}

    def handle_json_line(self, line: str) -> str:
        return json.dumps(self.handle_json_rpc(json.loads(line)))
