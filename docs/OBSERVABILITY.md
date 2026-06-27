# Observability Roadmap

ReflectiveAgent should expose telemetry for every learning and execution step.

## Events

- RunStarted
- HeuristicsRetrieved
- ToolCalled
- ToolFailed
- EvaluationCompleted
- ReflectionGenerated
- HeuristicStored
- RunFinished

## Metrics

- run count
- success rate
- average score
- token usage
- cost
- latency
- heuristic quality
- retrieval hit rate
- retry rate

## Suggested Integrations

- OpenTelemetry
- Prometheus
- Grafana
- LangSmith
- Arize Phoenix
- MLflow
