# API Layer

FastAPI REST endpoints organized by business capability.

## Endpoint Organization

- **v1/** - API version 1 endpoints (base routing)
- **health/** - Health check and readiness endpoints
- **evidence/** - Evidence management endpoints
- **retrieval/** - Evidence retrieval endpoints
- **authoring/** - Document authoring endpoints
- **quality/** - Quality assurance endpoints
- **safety/** - Safety analysis endpoints
- **reviewer/** - Review workflow endpoints
- **governance/** - Governance and compliance endpoints
- **integration/** - External integration endpoints

## Principles

- REST endpoints only (no business logic)
- Delegate to services layer
- Full async/await support
- Type hints on all parameters
- Pydantic schemas for validation
