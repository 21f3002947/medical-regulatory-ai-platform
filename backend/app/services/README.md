# Services

Business logic layer organized by business epic.

## Service Organization

- **evidence/** - Enterprise Evidence Store and management
  - ingestion/ - Document intake and preprocessing
  - parser/ - Content parsing and extraction
  - metadata/ - Metadata extraction and management
  - enrichment/ - UMLS and semantic enrichment
  - embeddings/ - Vector embeddings generation
  - audit/ - Evidence audit trail
  - storage/ - Persistent storage operations
- **retrieval/** - Evidence retrieval and ranking
- **authoring/** - Regulatory document authoring
- **quality/** - Quality assurance and validation
- **safety/** - Safety analysis and reporting
- **reviewer/** - Peer review workflows
- **governance/** - Governance and compliance
- **integration/** - External system integration

## Principles

- One service per business epic
- Pure business logic (no HTTP concerns)
- Async throughout
- Dependency injection
- Clear public interfaces
- No hardcoded secrets
- Comprehensive type hints
