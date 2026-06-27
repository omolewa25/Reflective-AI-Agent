# MCP Server

ReflectiveAgent now includes a dependency-light MCP-style JSON-RPC server shim.

## HTTP mode

List tools:

```bash
curl http://localhost:8000/mcp/tools
```

Call a tool:

```bash
curl -X POST http://localhost:8000/mcp/call \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"reflective.run","arguments":{"task":"Review intake for allergies and medications","domain":"healthcare"}}}'
```

## STDIO mode

```bash
python -m reflective_agents.mcp
```

Then send JSON-RPC lines to stdin.

## Tools

- `reflective.run`
- `reflective.search_memory`
- `reflective.list_domains`
- `reflective.graph_search`

In production, map `ReflectiveMCPServer` to the official MCP Python SDK transport.
