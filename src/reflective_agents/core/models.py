from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4
from pydantic import BaseModel, Field

class MemoryType(str, Enum):
    EPISODIC = "episodic"
    SEMANTIC = "semantic"
    PROCEDURAL = "procedural"
    FAILURE = "failure"
    GRAPH = "graph"

class TaskRequest(BaseModel):
    task: str
    domain: str = "healthcare"
    tenant_id: str = "demo"
    max_retries: int = 1
    use_multi_agent: bool = True
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ToolCall(BaseModel):
    name: str
    input: Dict[str, Any] = Field(default_factory=dict)
    output: Dict[str, Any] = Field(default_factory=dict)

class Heuristic(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str = "demo"
    domain: str = "generic"
    text: str
    memory_type: MemoryType = MemoryType.SEMANTIC
    quality_score: float = 0.0
    usefulness_score: float = 0.0
    version: int = 1
    parent_id: Optional[str] = None
    source_run_id: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class MemoryNode(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str = "demo"
    domain: str = "generic"
    kind: str
    label: str
    properties: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class MemoryEdge(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str = "demo"
    domain: str = "generic"
    source_id: str
    target_id: str
    relationship: str
    weight: float = 1.0
    properties: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class GraphTrace(BaseModel):
    nodes: List[MemoryNode] = Field(default_factory=list)
    edges: List[MemoryEdge] = Field(default_factory=list)

class Evaluation(BaseModel):
    success: bool
    score: float
    reasons: List[str] = Field(default_factory=list)
    metrics: Dict[str, float] = Field(default_factory=dict)

class Reflection(BaseModel):
    summary: str
    candidate_heuristics: List[str] = Field(default_factory=list)
    failure_points: List[str] = Field(default_factory=list)
    improvement_actions: List[str] = Field(default_factory=list)

class AgentMessage(BaseModel):
    agent: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AgentRun(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str
    domain: str
    task: str
    retrieved_heuristics: List[Heuristic] = Field(default_factory=list)
    trajectory: List[Dict[str, Any]] = Field(default_factory=list)
    tool_calls: List[ToolCall] = Field(default_factory=list)
    agent_messages: List[AgentMessage] = Field(default_factory=list)
    graph_trace: GraphTrace = Field(default_factory=GraphTrace)
    final_answer: str = ""
    evaluation: Optional[Evaluation] = None
    reflection: Optional[Reflection] = None
    attempts: int = 1
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DomainPackSpec(BaseModel):
    name: str
    description: str
    seed_heuristics: List[str] = Field(default_factory=list)
    evaluation_keywords: List[str] = Field(default_factory=list)
    required_fields: List[str] = Field(default_factory=list)
