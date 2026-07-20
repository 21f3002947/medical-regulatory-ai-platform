# Repositories

Data access layer using the repository pattern.

## Repository Categories

- **evidence/** - Evidence entity persistence
- **workflow/** - Workflow state and history
- **audit/** - Audit trail and compliance logs
- **document/** - Regulatory documents
- **user/** - User and team management

## Design Principles

- Repository pattern for data abstraction
- Async database operations
- Type-safe entity access
- Query filtering and pagination
- Transaction management
- No ORM leakage to upper layers

## Data Consistency

- ACID compliance for critical operations
- Evidence immutability guarantees
- Audit trail completeness
- Reference integrity
