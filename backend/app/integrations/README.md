# Integrations

External system integrations and dependencies.

## Integration Categories

- **umls/** - UMLS (Unified Medical Language System) for medical terminology
- **claude/** - Anthropic Claude API for AI/LLM capabilities
- **azure_blob/** - Azure Blob Storage for document storage
- **document_intelligence/** - Azure Document Intelligence for document processing
- **pgvector/** - PostgreSQL pgvector extension for embeddings
- **postgres/** - PostgreSQL database driver and pooling
- **notifications/** - Email, Slack, and messaging integrations

## Integration Principles

- External API only (no business logic)
- Error handling and retries
- Circuit breakers for reliability
- Configuration via environment variables
- Dependency injection
- Async/await patterns
- Structured logging
