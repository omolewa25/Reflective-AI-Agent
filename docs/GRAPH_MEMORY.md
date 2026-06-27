# Graph Memory

ReflectiveAgent now has an in-memory graph memory backend. It tracks relationships among:

- domains
- tasks
- runs
- retrieved heuristics
- learned heuristics

## API

```text
POST /graph/nodes
POST /graph/edges
GET /graph/search
GET /graph/neighbors/{node_id}
```

## Built-in relationships

```text
Domain HAS_SEED_HEURISTIC Heuristic
Task EXECUTED_AS Run
Heuristic USED_BY_RUN Run
Run LEARNED Heuristic
Run GENERATED_HEURISTIC Heuristic
```

This gives traceability from a recommendation back to the run and heuristic that influenced it.
