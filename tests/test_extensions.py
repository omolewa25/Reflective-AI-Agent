from fastapi.testclient import TestClient
from reflective_agents.api.main import app
from reflective_agents.core import ReflectiveEngine
from reflective_agents.core.models import TaskRequest, MemoryNode, MemoryEdge
from reflective_agents.domains import build_domain_registry
from reflective_agents.memory import InMemoryMemoryStore
from reflective_agents.mcp.server import ReflectiveMCPServer


def test_multi_agent_run_records_messages_and_graph():
    engine = ReflectiveEngine(InMemoryMemoryStore(), build_domain_registry())
    run = engine.run(TaskRequest(task="Review patient intake for allergies medications chief complaint", domain="healthcare", use_multi_agent=True))
    assert run.agent_messages
    assert any(m.agent == "PlannerAgent" for m in run.agent_messages)
    assert run.graph_trace.nodes


def test_graph_memory_neighbors():
    store = InMemoryMemoryStore()
    a = store.add_node(MemoryNode(id="a", kind="task", label="Task A"))
    b = store.add_node(MemoryNode(id="b", kind="run", label="Run B"))
    store.add_edge(MemoryEdge(source_id=a.id, target_id=b.id, relationship="EXECUTED_AS"))
    trace = store.neighbors("demo", "a", depth=1)
    assert len(trace.nodes) == 2
    assert len(trace.edges) == 1


def test_mcp_server_tool_call():
    engine = ReflectiveEngine(InMemoryMemoryStore(), build_domain_registry())
    server = ReflectiveMCPServer(engine)
    response = server.handle_json_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "reflective.list_domains", "arguments": {}}})
    assert "result" in response
    assert "healthcare" in response["result"]


def test_dashboard_and_graph_api():
    client = TestClient(app)
    client.post("/runs", json={"task":"Review patient intake for allergies medications chief complaint", "domain":"healthcare"})
    summary = client.get("/dashboard/summary")
    assert summary.status_code == 200
    assert summary.json()["runs"] >= 1
    graph = client.get("/graph/search", params={"query":"intake", "domain":"healthcare"})
    assert graph.status_code == 200
