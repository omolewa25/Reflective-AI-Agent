# ReflectiveAgent

**ReflectiveAgent** is a generic self-improving agent platform inspired by Experiential Reflective Learning (ERL). It can run tasks in any domain, evaluate outcomes, reflect on trajectories, create reusable heuristics, score them, version them, retrieve them for future work, and trace learning through graph memory.

Healthcare and PLM/manufacturing are included as domain packs, but the framework is domain-agnostic.

## Implemented in this build

- Generic ERL run pipeline
- Domain pack interface
- Healthcare domain pack
- PLM/manufacturing domain pack
- In-memory multi-tenant memory backend
- Heuristic retrieval
- Reflection engine
- Heuristic quality scoring
- Heuristic versioning
- Long-term memory types
- Human feedback learning
- Self-healing retry loop
- Multi-agent orchestration runtime
- Graph memory with nodes, edges, search, and neighbor traversal
- MCP-style JSON-RPC server shim
- FastAPI backend
- Built-in dashboard at `/dashboard`
- CLI
- Benchmark endpoint
- Tests
- Dockerfile and docker-compose

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn reflective_agents.api.main:app --reload
```

Open:

```text
http://localhost:8000/docs
http://localhost:8000/dashboard
```

## Run CLI

```bash
python -m reflective_agents.cli.main run --task "Review this intake note for missing info" --domain healthcare
```

## Run tests

```bash
pytest -q
```

## Example API request

```bash
curl -X POST http://localhost:8000/runs \
  -H 'Content-Type: application/json' \
  -d '{"task":"Review patient intake note for missing allergies and meds","domain":"healthcare","tenant_id":"demo"}'
```

## MCP-style HTTP call

```bash
curl -X POST http://localhost:8000/mcp/call \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"reflective.run","arguments":{"task":"Map URS to SRS and test evidence","domain":"plm"}}}'
```

## Repository layout

```text
src/reflective_agents/        Installable package (single import namespace)
  core/                        Core data models, engine, scoring, domain interface
  agents/                      Planner, executor, critic, reflector, evaluator, orchestrator
  memory/                      Memory interfaces, in-memory store, graph + vector backends, compression
  domains/                     Domain packs (healthcare, plm)
  platform/                    events, tools, prompts, providers, plugins, scheduler, cost, security, workflows
  enterprise/                  auth, observability, benchmarks, reviews, marketplace, learning strategies
  templates/                   Domain template pack scaffolds
  api/                         FastAPI app and dashboard route
  cli/                         Command line interface
  mcp/                         MCP facade and JSON-RPC server shim
  sdk/                         First-party Python client

clients/                      Non-Python SDK scaffolds (csharp, go, java, typescript, grpc)
deploy/                       Deployment scaffolds (docker, kubernetes, helm, cloud targets)
docs/                         Implementation docs
examples/                     Example scripts
tests/                        Unit tests
```

## Production next steps

For production, add PostgreSQL/pgvector, Neo4j/Memgraph, auth/RBAC, real LLM providers, Celery/Redis background learning jobs, OpenTelemetry, and a full Next.js dashboard.


## v4 Open-Source Platform Extensions

This build adds open-source framework foundations beyond the ERL/MCP/dashboard/graph/multi-agent features:

- Plugin architecture for memory, reflection, evaluation, retrieval, embeddings, storage, LLM providers, tools, and learning strategies
- LLM provider abstraction with an `EchoProvider` example
- Vector store abstraction with an in-memory implementation
- Graph store abstraction ready for Neo4j, Memgraph, Neptune, and FalkorDB adapters
- Tool registry with call counts, failures, and latency metrics
- Event bus for run/tool/reflection/memory lifecycle events
- Prompt registry with version history and diffs
- Security guard hooks for PII, secrets, and prompt-injection scanning
- Cost tracker for provider calls, token usage, latency, and cost
- YAML workflow builder
- Scheduler foundation for background jobs
- Marketplace manifest schema for community extensions
- Customer support template pack scaffold
- Kubernetes, Helm, and GitHub Actions scaffolds

Useful endpoints:

```text
GET  /open-source/extensions
GET  /providers
POST /providers/complete
GET  /events
POST /events
POST /security/scan
GET  /cost/summary
GET  /tools
POST /tools/{tool_name}/call
POST /prompts/{name}
GET  /prompts/{name}
GET  /scheduler/jobs
```

See `docs/OPEN_SOURCE_EXTENSIONS.md` for details.


## v5: 25 Open-Source Extension Integration

This build integrates the full 1-25 open-source roadmap as working framework modules, APIs, or production-ready scaffolds. See `docs/OPEN_SOURCE_25_EXTENSIONS.md`.

New v5 areas include enterprise auth/RBAC, observability, benchmark suites, human review queue, memory compression and heuristic merging, learning strategy API, SDK scaffolds, template/agent marketplace, cloud deployment targets, and a VS Code extension scaffold.

Useful v5 endpoints:

```text
GET  /v5/extensions
POST /auth/check
GET  /observability/summary
GET  /benchmarks/suites
POST /benchmarks/run-lite
POST /memory/compress
POST /reviews
GET  /reviews
POST /reviews/{item_id}/decision
GET  /marketplace/packages
POST /marketplace/packages
GET  /learning/strategies
POST /learning/strategies/{name}/score
GET  /sdks
GET  /deployment/targets
GET  /vscode/status
```

## Author

**Omolewa Adaramola**

- GitHub: [@omolewa25](https://github.com/omolewa25)
- LinkedIn: [omolewa-adaramola](https://www.linkedin.com/in/omolewa-adaramola)
- Email: [adaramolaomolewa25@gmail.com](mailto:adaramolaomolewa25@gmail.com)
