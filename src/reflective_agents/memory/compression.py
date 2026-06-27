from __future__ import annotations
from dataclasses import dataclass
from collections import defaultdict
from reflective_agents.core.models import Heuristic

@dataclass
class CompressionReport:
    original_count: int
    compressed_count: int
    merged_groups: int
    heuristics: list[Heuristic]

class MemoryCompressor:
    """Simple heuristic consolidation engine. Replace this with an LLM summarizer in production."""
    def compress(self, heuristics: list[Heuristic]) -> CompressionReport:
        groups: dict[str, list[Heuristic]] = defaultdict(list)
        for h in heuristics:
            key = " ".join(sorted(set(h.text.lower().split()) & {"verify","check","review","validate","route","summarize","before","always"})) or h.text.lower()[:30]
            groups[key].append(h)
        compressed: list[Heuristic] = []
        merged = 0
        for group in groups.values():
            best = max(group, key=lambda h: h.quality_score + h.usefulness_score)
            if len(group) > 1:
                merged += 1
                best = best.model_copy(update={"text": self._merge_text([h.text for h in group]), "version": max(h.version for h in group)+1, "tags": sorted(set(sum([h.tags for h in group], [])) | {"compressed"})})
            compressed.append(best)
        return CompressionReport(len(heuristics), len(compressed), merged, compressed)
    def _merge_text(self, texts: list[str]) -> str:
        shortest = min(texts, key=len).strip().rstrip('.')
        return f"Generalized heuristic: {shortest}. Apply this consistently when similar task conditions appear."
