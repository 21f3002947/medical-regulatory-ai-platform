# Technical Design Specification (TDS) v2.0

## Epic 1 -- Domain Foundation (Milestone 1B)

**Version:** 2.0\
**Status:** Approved for Implementation Baseline\
**Target Milestone:** 1B

------------------------------------------------------------------------

# 1. Purpose

This document defines the technical architecture and implementation
standards for Milestone 1B.

Milestone 1A delivered the enterprise infrastructure. Milestone 1B
extends that infrastructure with production-ready domain metadata while
preserving all validated architectural decisions.

------------------------------------------------------------------------

# 2. Objectives

-   Preserve Milestone 1A architecture.
-   Introduce foundational domain entities.
-   Maintain repository-ready design.
-   Prepare for future Evidence, Search, Writing and Review modules.
-   Avoid architectural redesign in later milestones.

------------------------------------------------------------------------

# 3. Milestone 1A Foundation (Must Reuse)

The implementation SHALL reuse the following validated components
without redesign:

-   Enterprise DatabaseManager
-   Async SQLAlchemy
-   PostgreSQL
-   Alembic
-   BaseORMModel
-   UUIDMixin
-   TimestampMixin

No alternative database abstraction shall be introduced.

------------------------------------------------------------------------

# 4. Architecture Principles

-   Evidence First
-   Domain Driven Design (lightweight)
-   Async by Default
-   Repository Pattern
-   Quality by Design
-   Human-in-the-loop
-   Explainable & Traceable AI

------------------------------------------------------------------------

# 5. Layered Architecture

Presentation Layer - Future FastAPI APIs

Application Layer - Services (future)

Domain Layer - ORM Models - Business Rules

Infrastructure Layer - DatabaseManager - SQLAlchemy - Alembic

Persistence Layer - PostgreSQL

------------------------------------------------------------------------

# 6. Package Structure

app/ db/ models/ reference/ regulatory/ validation/ repositories/
services/ core/

No restructuring of Milestone 1A folders is permitted.

------------------------------------------------------------------------

# 7. Entities Introduced

## Reference

-   DocumentType
-   EvidenceType
-   ProcessingStage
-   ParserProvider
-   EmbeddingModel

## Regulatory

-   RegulatoryAuthority
-   SubmissionType
-   TemplateType

## Validation

-   ValidationRule
-   ValidationSeverity
-   ValidationStatus

------------------------------------------------------------------------

# 8. ORM Standards

Every entity SHALL:

-   inherit BaseORMModel
-   use UUID primary key
-   include created_at
-   include updated_at
-   use SQLAlchemy 2.x typed mappings
-   define **tablename**

------------------------------------------------------------------------

# 9. Repository Standards

Repositories are not fully implemented in this milestone but all
entities must remain repository compatible.

Repositories shall: - encapsulate persistence - avoid business logic -
remain async - return ORM entities

------------------------------------------------------------------------

# 10. Naming Standards

Classes: - PascalCase

Database Tables: - snake_case

Columns: - snake_case

Primary Key: - id

Foreign Keys: - `<entity>`{=html}\_id

------------------------------------------------------------------------

# 11. Transaction Strategy

-   AsyncSession only
-   One transaction per service operation
-   Commit through DatabaseManager session
-   Rollback on exception

------------------------------------------------------------------------

# 12. Error Handling

-   Raise domain specific exceptions
-   Never swallow SQLAlchemy exceptions
-   Preserve transaction consistency

------------------------------------------------------------------------

# 13. Logging

Future services shall use structured logging.

Models shall not contain logging logic.

------------------------------------------------------------------------

# 14. Non-Functional Requirements

-   Async execution
-   Production scalability
-   Clean architecture
-   Testability
-   Maintainability
-   Extensibility

------------------------------------------------------------------------

# 15. Design Decisions

Accepted decisions:

-   Continue DatabaseManager
-   Continue Alembic
-   Continue BaseORMModel
-   Continue UUID strategy
-   Continue Timestamp strategy

Rejected decisions:

-   Direct database access
-   Synchronous ORM
-   Duplicate database managers
-   Hardcoded lookup values

------------------------------------------------------------------------

# 16. Future Integration

Milestone 1B provides metadata for:

-   Study Management
-   Document Management
-   Evidence Extraction
-   Vector Search
-   Medical Writing
-   Quality Review
-   LangGraph Agents

------------------------------------------------------------------------

# 17. Exit Criteria

Milestone 1B is complete when:

-   All entities implemented.
-   Migration generated.
-   Migration succeeds.
-   CRUD smoke tests pass.
-   Architecture remains compatible with Milestone 1A.
-   No architectural regression introduced.

------------------------------------------------------------------------

# 18. Implementation Constraints

Claude implementation must:

-   Preserve existing architecture.
-   Not redesign DatabaseManager.
-   Not modify mixins.
-   Not change Alembic configuration.
-   Not introduce synchronous code.
-   Keep code repository-ready.

This document is the authoritative technical baseline for Milestone 1B.
