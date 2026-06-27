from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from reflective_agents.core.models import TaskRequest, MemoryType, MemoryNode, MemoryEdge
from reflective_agents.api.deps import engine, memory
from reflective_agents.mcp.server import ReflectiveMCPServer

app = FastAPI(title="ReflectiveAgent", version="0.3.0", description="Generic self-improving agent platform")
mcp_server = ReflectiveMCPServer(engine)

class SearchRequest(BaseModel):
    tenant_id: str = "demo"
    domain: str = "healthcare"
    query: str
    top_k: int = 5
    memory_type: MemoryType | None = None

class FeedbackRequest(BaseModel):
    tenant_id: str = "demo"
    domain: str = "healthcare"
    text: str
    usefulness_score: float = 0.5

class GraphNodeRequest(BaseModel):
    tenant_id: str = "demo"
    domain: str = "generic"
    kind: str
    label: str
    properties: dict = {}

class GraphEdgeRequest(BaseModel):
    tenant_id: str = "demo"
    domain: str = "generic"
    source_id: str
    target_id: str
    relationship: str
    weight: float = 1.0
    properties: dict = {}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/domains")
def domains():
    return {name: pack.spec().model_dump() for name, pack in engine.domains.items()}

@app.post("/runs")
def create_run(request: TaskRequest):
    try:
        return engine.run(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.get("/runs")
def list_runs(tenant_id: str = Query("demo"), limit: int = Query(50)):
    return memory.list_runs(tenant_id=tenant_id, limit=limit)

@app.get("/runs/{run_id}")
def get_run(run_id: str, tenant_id: str = Query("demo")):
    run = memory.get_run(run_id, tenant_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run

@app.get("/heuristics")
def list_heuristics(tenant_id: str = Query("demo"), domain: str | None = Query(None)):
    return memory.list_heuristics(tenant_id=tenant_id, domain=domain)

@app.post("/heuristics/search")
def search_heuristics(request: SearchRequest):
    return memory.search_heuristics(request.tenant_id, request.domain, request.query, request.top_k, request.memory_type)

@app.post("/feedback")
def add_feedback(request: FeedbackRequest):
    from reflective_agents.core.models import Heuristic
    from reflective_agents.core.scoring import HeuristicScorer
    scorer = HeuristicScorer()
    quality, mem_type, tags = scorer.score(request.text)
    h = Heuristic(
        tenant_id=request.tenant_id,
        domain=request.domain,
        text=request.text,
        quality_score=quality,
        usefulness_score=request.usefulness_score,
        memory_type=mem_type,
        tags=[*tags, "human-feedback"],
    )
    return memory.save_heuristic(h)

@app.post("/benchmarks/simple")
def simple_benchmark(tasks: list[TaskRequest]):
    runs = [engine.run(t) for t in tasks]
    avg = sum((r.evaluation.score if r.evaluation else 0.0) for r in runs) / max(1, len(runs))
    return {"count": len(runs), "average_score": avg, "runs": runs}

@app.get("/dashboard/summary")
def dashboard_summary(tenant_id: str = Query("demo")):
    runs = memory.list_runs(tenant_id, limit=500)
    heuristics = memory.list_heuristics(tenant_id)
    avg_score = sum((r.evaluation.score if r.evaluation else 0.0) for r in runs) / max(1, len(runs))
    success_rate = sum(1 for r in runs if r.evaluation and r.evaluation.success) / max(1, len(runs))
    by_domain = {}
    for r in runs:
        by_domain.setdefault(r.domain, {"runs": 0, "score": 0.0})
        by_domain[r.domain]["runs"] += 1
        by_domain[r.domain]["score"] += r.evaluation.score if r.evaluation else 0.0
    for d in by_domain.values():
        d["average_score"] = d["score"] / max(1, d["runs"])
        del d["score"]
    return {"runs": len(runs), "heuristics": len(heuristics), "average_score": avg_score, "success_rate": success_rate, "by_domain": by_domain}

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page():
    return """
    <!doctype html><html><head><title>ReflectiveAgent Dashboard</title>
    <style>body{font-family:Arial;margin:40px;max-width:1100px} .cards{display:flex;gap:16px;flex-wrap:wrap}.card{border:1px solid #ddd;border-radius:12px;padding:18px;min-width:180px;box-shadow:0 1px 3px #ddd}.value{font-size:32px;font-weight:700}pre{background:#f7f7f7;padding:12px;border-radius:8px}</style></head>
    <body><h1>ReflectiveAgent Dashboard</h1><p>Learning metrics for the demo tenant.</p><div class="cards" id="cards"></div><h2>Domain breakdown</h2><pre id="domains"></pre>
    <script>
    fetch('/dashboard/summary').then(r=>r.json()).then(d=>{
      const cards=document.getElementById('cards');
      const items=[['Runs',d.runs],['Heuristics',d.heuristics],['Avg score',d.average_score.toFixed(2)],['Success rate',(d.success_rate*100).toFixed(0)+'%']];
      cards.innerHTML=items.map(x=>`<div class="card"><div>${x[0]}</div><div class="value">${x[1]}</div></div>`).join('');
      document.getElementById('domains').textContent=JSON.stringify(d.by_domain,null,2);
    });
    </script></body></html>
    """

@app.post("/graph/nodes")
def add_graph_node(request: GraphNodeRequest):
    return memory.add_node(MemoryNode(**request.model_dump()))

@app.post("/graph/edges")
def add_graph_edge(request: GraphEdgeRequest):
    return memory.add_edge(MemoryEdge(**request.model_dump()))

@app.get("/graph/search")
def graph_search(tenant_id: str = Query("demo"), domain: str = Query("healthcare"), query: str = Query(""), limit: int = Query(10)):
    return memory.search_nodes(tenant_id, domain, query, limit)

@app.get("/graph/neighbors/{node_id}")
def graph_neighbors(node_id: str, tenant_id: str = Query("demo"), depth: int = Query(1)):
    return memory.neighbors(tenant_id, node_id, depth)

@app.get("/mcp/tools")
def mcp_tools():
    return {"tools": mcp_server.list_tools()}

@app.post("/mcp/call")
def mcp_call(payload: dict):
    return mcp_server.handle_json_rpc(payload)

# ---- Open-source platform extension endpoints ----
from reflective_agents.platform.plugins import PluginRegistry, PluginMetadata
from reflective_agents.platform.events import event_bus
from reflective_agents.platform.prompts import PromptRegistry
from reflective_agents.platform.security import SecurityGuard
from reflective_agents.platform.cost import CostTracker, CostEvent
from reflective_agents.platform.tools import ToolRegistry, ToolDefinition
from reflective_agents.platform.scheduler import InProcessScheduler, ScheduledJob
from reflective_agents.platform.providers import ProviderRegistry, LLMMessage

plugin_registry = PluginRegistry()
prompt_registry = PromptRegistry()
security_guard = SecurityGuard()
cost_tracker = CostTracker()
tool_registry = ToolRegistry()
scheduler = InProcessScheduler()
provider_registry = ProviderRegistry()

# Seed useful examples for /open-source/* endpoints.
prompt_registry.add("reflector.default", "Reflect on the run and extract reusable, domain-independent heuristics.")
scheduler.add_job(ScheduledJob(name="nightly-memory-consolidation", action="memory_consolidation", cron="0 2 * * *"))
scheduler.register_handler("memory_consolidation", lambda job: {"status": "ok", "job": job.name, "message": "Memory consolidation hook executed."})

def _sample_tool(text: str) -> dict:
    return {"length": len(text), "words": len(text.split())}
tool_registry.register(ToolDefinition(name="text_stats", func=_sample_tool, description="Return basic text statistics."))

@app.get("/open-source/extensions")
def open_source_extensions():
    return {
        "version": "0.4.0",
        "capabilities": [
            "plugin_architecture", "llm_provider_abstraction", "vector_store_abstraction",
            "graph_store_abstraction", "tool_registry", "event_bus", "scheduler",
            "prompt_registry", "security_hooks", "cost_tracking", "marketplace_manifest",
            "workflow_builder", "deployment_scaffolds", "learning_strategy_api"
        ]
    }

@app.get("/plugins")
def list_plugins():
    return plugin_registry.list()

@app.get("/providers")
def list_providers():
    return {"providers": provider_registry.list()}

@app.post("/providers/complete")
def provider_complete(payload: dict):
    provider = provider_registry.get(payload.get("provider", "echo"))
    response = provider.complete(payload.get("prompt", ""))
    cost_tracker.record(CostEvent(provider=provider.name, model=response.model, tokens_in=response.tokens_in, tokens_out=response.tokens_out, cost_usd=response.cost_usd))
    event_bus.publish("ProviderCompleted", provider=provider.name, model=response.model)
    return response

@app.get("/events")
def recent_events(limit: int = Query(50)):
    return event_bus.recent(limit)

@app.post("/events")
def publish_event(payload: dict):
    return event_bus.publish(payload.get("type", "CustomEvent"), **payload.get("payload", {}))

@app.post("/security/scan")
def security_scan(payload: dict):
    text = payload.get("text", "")
    return {"findings": security_guard.scan(text), "masked": security_guard.mask(text)}

@app.get("/cost/summary")
def cost_summary():
    return cost_tracker.summary()

@app.get("/tools")
def list_tools_registry():
    return {"tools": tool_registry.list()}

@app.post("/tools/{tool_name}/call")
def call_registered_tool(tool_name: str, payload: dict):
    result = tool_registry.get(tool_name).call(**payload)
    event_bus.publish("ToolCalled", tool=tool_name)
    return {"tool": tool_name, "result": result}

@app.post("/prompts/{name}")
def add_prompt(name: str, payload: dict):
    prompt = prompt_registry.add(name, payload.get("template", ""), payload.get("metrics", {}))
    event_bus.publish("PromptVersionCreated", prompt=name, version=prompt.version)
    return prompt

@app.get("/prompts/{name}")
def prompt_history(name: str):
    return prompt_registry.history(name)

@app.get("/prompts/{name}/diff")
def prompt_diff(name: str, v1: int = Query(1), v2: int = Query(2)):
    return {"diff": prompt_registry.diff(name, v1, v2)}

@app.get("/scheduler/jobs")
def list_scheduler_jobs():
    return scheduler.list_jobs()

@app.post("/scheduler/jobs/{name}/run")
def run_scheduler_job(name: str):
    result = scheduler.run_now(name)
    event_bus.publish("ScheduledJobRan", job=name)
    return result


# ---- v5 open-source extension coverage endpoints ----
from reflective_agents.enterprise.auth import ApiKeyAuthProvider, RBACPolicy
from reflective_agents.enterprise.observability import Telemetry
from reflective_agents.enterprise.benchmarks import BenchmarkCase, BenchmarkSuite, built_in_suites
from reflective_agents.memory.compression import MemoryCompressor
from reflective_agents.enterprise.reviews import HumanReviewQueue, ReviewItem
from reflective_agents.enterprise.marketplace import MarketplaceRegistry, MarketplacePackage
from reflective_agents.enterprise.learning import ERLLearningStrategy, ReflexionStrategy, HumanFeedbackStrategy, ReinforcementStyleStrategy, CaseBasedReasoningStrategy

telemetry = Telemetry()
auth_provider = ApiKeyAuthProvider()
rbac_policy = RBACPolicy()
review_queue = HumanReviewQueue()
marketplace_registry = MarketplaceRegistry()
learning_strategies = {
    "erl": ERLLearningStrategy(),
    "reflexion": ReflexionStrategy(),
    "human_feedback": HumanFeedbackStrategy(),
    "reinforcement_style": ReinforcementStyleStrategy(),
    "case_based_reasoning": CaseBasedReasoningStrategy(),
}
marketplace_registry.publish(MarketplacePackage(name="healthcare", kind="domain_pack", description="Healthcare admin learning pack", tags=["healthcare","domain"]))
marketplace_registry.publish(MarketplacePackage(name="planner", kind="agent", description="Planner agent scaffold", tags=["agent","planning"]))

@app.get("/v5/extensions")
def v5_extensions():
    return {
        "version": "0.5.0",
        "implemented_or_scaffolded": 25,
        "docs": "docs/OPEN_SOURCE_25_EXTENSIONS.md",
        "items": [
            "plugin_architecture", "multi_llm_providers", "multi_vector_dbs", "multi_graph_dbs", "memory_backends",
            "tool_registry", "agent_registry", "workflow_builder", "event_bus", "scheduler", "human_review_ui",
            "knowledge_graph_explorer", "enterprise_auth", "observability", "benchmark_suite", "prompt_registry",
            "memory_compression", "heuristic_merging", "cost_optimizer", "security_layer", "sdks",
            "template_marketplace", "agent_marketplace", "cloud_deployment", "vscode_extension"
        ]
    }

@app.post("/auth/check")
def auth_check(payload: dict):
    principal = auth_provider.authenticate(payload.get("token", "dev-key"))
    action = payload.get("action", "runs:read")
    return {"principal": principal, "action": action, "allowed": rbac_policy.allowed(principal, action)}

@app.get("/observability/summary")
def observability_summary():
    telemetry.record_metric("api.observability.summary", 1)
    return telemetry.summary()

@app.get("/benchmarks/suites")
def benchmark_suites():
    return {"suites": built_in_suites()}

@app.post("/benchmarks/run-lite")
def run_lite_benchmark(payload: dict):
    cases = [BenchmarkCase(**c) for c in payload.get("cases", [{"name":"smoke","task":"Review intake note for missing meds","domain":"healthcare","expected_keywords":["healthcare"]}])]
    suite = BenchmarkSuite(payload.get("name", "custom-lite"), cases)
    return suite.run(engine.run)

@app.post("/memory/compress")
def compress_memory(payload: dict):
    tenant_id = payload.get("tenant_id", "demo")
    domain = payload.get("domain")
    heuristics = memory.list_heuristics(tenant_id=tenant_id, domain=domain)
    return MemoryCompressor().compress(heuristics)

@app.post("/reviews")
def submit_review(payload: dict):
    return review_queue.submit(ReviewItem(text=payload.get("text", ""), tenant_id=payload.get("tenant_id", "demo"), domain=payload.get("domain", "generic")))

@app.get("/reviews")
def list_reviews(status: str | None = Query(None)):
    return review_queue.list(status)

@app.post("/reviews/{item_id}/decision")
def review_decision(item_id: str, payload: dict):
    return review_queue.decide(item_id, payload.get("status", "approved"), payload.get("reviewer", "system"), payload.get("notes", ""))

@app.get("/marketplace/packages")
def marketplace_packages(kind: str | None = Query(None)):
    return marketplace_registry.list(kind)

@app.post("/marketplace/packages")
def publish_marketplace_package(payload: dict):
    return marketplace_registry.publish(MarketplacePackage(**payload))

@app.get("/learning/strategies")
def list_learning_strategies():
    return {"strategies": [s.metadata for s in learning_strategies.values()]}

@app.post("/learning/strategies/{name}/score")
def score_with_learning_strategy(name: str, payload: dict):
    if name not in learning_strategies:
        raise HTTPException(status_code=404, detail="Learning strategy not found")
    return {"strategy": name, "score": learning_strategies[name].score(payload.get("heuristic", ""))}

@app.get("/sdks")
def sdk_status():
    return {"python":"implemented", "typescript":"scaffold", "java":"scaffold", "go":"scaffold", "csharp":"scaffold", "rest":"implemented", "grpc":"scaffold"}

@app.get("/deployment/targets")
def deployment_targets():
    return {"targets": ["docker_compose", "kubernetes", "helm", "aws_ecs", "azure_container_apps", "gcp_cloud_run"]}

@app.get("/vscode/status")
def vscode_status():
    return {"extension_scaffold": "vscode-extension/", "command": "ReflectiveAgent: Open Dashboard"}
