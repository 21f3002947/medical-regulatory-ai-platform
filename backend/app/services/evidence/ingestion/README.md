# Evidence Ingestion Service

Handles document intake and initial processing.

## Responsibilities

- Document upload handling
- File format validation
- Document metadata extraction
- Initial content preprocessing
- Storage preparation

## Key Operations

- `ingest_document()` - Process uploaded document
- `validate_document()` - Validate document format and content
- `extract_initial_metadata()` - Extract basic metadata

## Dependencies

- Parser service
- Storage service
- Audit service
