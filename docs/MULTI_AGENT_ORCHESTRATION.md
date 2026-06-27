# Multi-Agent Orchestration

ReflectiveAgent now includes a deterministic multi-agent runtime:

```text
PlannerAgent
  -> ExecutorAgent
  -> EvaluatorAgent
  -> CriticAgent
  -> ReflectorAgent
  -> Memory writer
```

The runtime records `agent_messages` on every run so the dashboard and API can explain what each agent contributed.

The class `MultiAgentOrchestrator` is intentionally dependency-light, but it is shaped so it can later be swapped with LangGraph.
