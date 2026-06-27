# Open-Source Extensions Added in v4

This release adds scaffolding and working abstractions that make ReflectiveAgent easier to open-source, extend, and package.

## Added Capability Areas

1. Plugin architecture
2. LLM provider abstraction
3. Vector database abstraction
4. Graph database abstraction
5. Tool registry with usage metrics
6. Agent/workflow registry foundation
7. YAML workflow builder
8. Event bus
9. Scheduler foundation
10. Human-review/prompt governance primitives
11. Prompt registry with versioning and diffs
12. Security guard hooks for PII, secrets, and prompt injection
13. Cost tracker
14. Marketplace manifest schema
15. Customer support template/domain pack scaffold
16. Observability documentation
17. Deployment scaffolds for Docker, Kubernetes, and Helm
18. GitHub Actions CI scaffold
19. SDK/CLI extension points
20. LearningStrategy plugin API

## Design Goal

The platform should let the community contribute memory stores, LLM providers, vector databases, graph stores, tools, domain packs, and learning strategies without modifying the core runtime.

## Key Interfaces

- `ReflectivePlugin`
- `MemoryPlugin`
- `ReflectionPlugin`
- `EvaluationPlugin`
- `RetrieverPlugin`
- `EmbeddingPlugin`
- `StoragePlugin`
- `LLMProviderPlugin`
- `ToolPlugin`
- `LearningStrategyPlugin`

## Provider Targets

The abstraction is ready for implementations such as OpenAI, Anthropic, Gemini, Azure OpenAI, AWS Bedrock, Ollama, vLLM, LM Studio, and OpenRouter.

## Vector Store Targets

The abstraction is ready for pgvector, Pinecone, Qdrant, Milvus, Weaviate, Chroma, and LanceDB.

## Graph Store Targets

The abstraction is ready for Neo4j, Memgraph, Amazon Neptune, and FalkorDB.

## Security Hooks

The initial security layer can detect and mask:

- emails
- SSN-like patterns
- likely secrets
- prompt-injection phrases

## Marketplace

The manifest schema provides a common format for publishing:

- domain packs
- tools
- agents
- evaluators
- reflectors
- learning strategies
- memory plugins

## What Still Requires Production Work

These are extension points and first implementations, not full enterprise connectors. Production implementations should add real provider SDKs, authentication, signed plugin distribution, persistent stores, and full UI workflows.
