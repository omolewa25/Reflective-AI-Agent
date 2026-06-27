from __future__ import annotations
from dataclasses import dataclass, field

@dataclass
class MarketplacePackage:
    name: str
    kind: str
    version: str = "0.1.0"
    description: str = ""
    author: str = ""
    tags: list[str] = field(default_factory=list)

class MarketplaceRegistry:
    def __init__(self): self.packages: dict[str, MarketplacePackage] = {}
    def publish(self, package: MarketplacePackage) -> MarketplacePackage:
        self.packages[f"{package.kind}:{package.name}"] = package
        return package
    def list(self, kind: str | None = None) -> list[MarketplacePackage]:
        return [p for p in self.packages.values() if kind is None or p.kind == kind]
