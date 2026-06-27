from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Iterable, Set

@dataclass
class Principal:
    subject: str
    tenant_id: str = "demo"
    roles: Set[str] = field(default_factory=set)

class AuthProvider:
    """Authentication abstraction for OAuth, SAML, LDAP, API key, etc."""
    name = "base"
    def authenticate(self, token: str) -> Principal:
        raise NotImplementedError

class ApiKeyAuthProvider(AuthProvider):
    name = "api_key"
    def __init__(self, keys: Dict[str, Principal] | None = None):
        self.keys = keys or {"dev-key": Principal(subject="dev", roles={"admin", "developer"})}
    def authenticate(self, token: str) -> Principal:
        if token not in self.keys:
            raise PermissionError("invalid API key")
        return self.keys[token]

class RBACPolicy:
    def __init__(self):
        self.permissions: Dict[str, Set[str]] = {
            "admin": {"*"},
            "developer": {"runs:create", "runs:read", "heuristics:read", "prompts:write"},
            "reviewer": {"heuristics:read", "heuristics:approve", "feedback:write"},
            "viewer": {"runs:read", "heuristics:read", "dashboard:read"},
        }
    def allowed(self, principal: Principal, action: str) -> bool:
        for role in principal.roles:
            perms = self.permissions.get(role, set())
            if "*" in perms or action in perms:
                return True
        return False
