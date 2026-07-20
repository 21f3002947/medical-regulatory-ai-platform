# Evidence Parser Service

Extracts content and structure from documents.

## Responsibilities

- PDF, Word, and text parsing
- Content extraction
- Section and hierarchy identification
- Table and figure parsing
- Preservation of document structure

## Key Operations

- `parse_document()` - Extract document content
- `identify_sections()` - Identify document sections
- `extract_tables()` - Extract tabular data
- `extract_figures()` - Extract and describe figures

## Dependencies

- Azure Document Intelligence integration
- Metadata service
