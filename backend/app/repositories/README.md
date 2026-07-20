# Repositories

Data access layer using the repository pattern.

## Overview

Repositories provide a clean abstraction over the data layer, supporting:
- Database queries
- Entity retrieval and persistence
- Filtering and pagination
- Transaction management

## Structure

Each repository corresponds to a domain entity:
- `evidence_repository.py` - Evidence data access
- `document_repository.py` - Document data access
- etc.

## Patterns

- Use async methods for I/O
- Return domain models, not ORM objects
- Implement filtering as method parameters
