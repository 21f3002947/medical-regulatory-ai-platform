# Workflows

LangGraph multi-agent orchestration and state machine definitions.

## Workflow Categories

- **ingestion/** - Document ingestion and evidence extraction workflows
- **retrieval/** - Evidence retrieval and ranking workflows
- **authoring/** - Regulatory document authoring workflows
- **review/** - Peer review and approval workflows
- **publication/** - Document publication and distribution workflows
- **shared/** - Shared workflow utilities and state definitions

## Design Principles

- LangGraph graph definitions
- Clear input/output schemas using Pydantic
- Full type hints
- State machine patterns
- Error handling and retries
- Human-in-the-loop checkpoints
- Audit trail integration

## State Management

All workflows use structured state with:
- Evidence traceability
- Workflow step history
- User action tracking
- Compliance audit logs
