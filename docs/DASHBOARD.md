# ReflectiveAgent Dashboard

This build includes a lightweight built-in dashboard served by FastAPI at:

```text
http://localhost:8000/dashboard
```

It shows:

- total runs
- total learned heuristics
- average score
- success rate
- domain breakdown

For a full Next.js dashboard later, consume these APIs:

```text
GET /dashboard/summary
GET /runs
GET /heuristics
GET /graph/search
GET /graph/neighbors/{node_id}
```
