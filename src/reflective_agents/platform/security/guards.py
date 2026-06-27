from __future__ import annotations
from dataclasses import dataclass
import re

@dataclass
class SecurityFinding:
    kind: str
    severity: str
    message: str

class SecurityGuard:
    EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
    SECRET = re.compile(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"]?[^'\"\s]+")
    INJECTION = re.compile(r"(?i)(ignore previous instructions|developer message|system prompt|jailbreak)")
    def scan(self, text: str) -> list[SecurityFinding]:
        findings=[]
        if self.EMAIL.search(text): findings.append(SecurityFinding("pii.email", "medium", "Possible email address detected."))
        if self.SSN.search(text): findings.append(SecurityFinding("pii.ssn", "high", "Possible SSN detected."))
        if self.SECRET.search(text): findings.append(SecurityFinding("secret", "high", "Possible secret detected."))
        if self.INJECTION.search(text): findings.append(SecurityFinding("prompt_injection", "high", "Possible prompt injection detected."))
        return findings
    def mask(self, text: str) -> str:
        text = self.EMAIL.sub("[EMAIL]", text)
        text = self.SSN.sub("[SSN]", text)
        text = self.SECRET.sub("[SECRET]", text)
        return text
