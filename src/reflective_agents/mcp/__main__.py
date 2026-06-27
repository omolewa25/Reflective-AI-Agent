import sys
from reflective_agents.api.deps import engine
from reflective_agents.mcp.server import ReflectiveMCPServer

server = ReflectiveMCPServer(engine)
for line in sys.stdin:
    line = line.strip()
    if line:
        print(server.handle_json_line(line), flush=True)
