from __future__ import annotations
import json, urllib.request

class ReflectiveAgentClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")
    def run(self, task: str, domain: str = "generic", tenant_id: str = "demo") -> dict:
        data = json.dumps({"task": task, "domain": domain, "tenant_id": tenant_id}).encode()
        req = urllib.request.Request(f"{self.base_url}/runs", data=data, headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
