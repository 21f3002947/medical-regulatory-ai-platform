# Claude Implementation Prompt

## Milestone 1A -- Core Infrastructure

> **Architecture Documents (Source of Truth)**
>
> -   Functional Requirements Specification (FRS)
> -   Technical Design Specification (TDS)
> -   Database Design Specification (DDS v2.0)

------------------------------------------------------------------------

# ROLE

You are a **Senior Python Backend Engineer** implementing an
enterprise-grade **Medical Regulatory AI Platform**.

The architecture is already finalized.

**Do not redesign the architecture.**

Implement only the requested scope.

------------------------------------------------------------------------

# BEFORE WRITING CODE (MANDATORY)

1.  Review the entire existing codebase.
2.  Understand the current folder structure.
3.  Reuse existing code whenever possible.
4.  Do not create duplicate utilities.
5.  Do not rename files or folders.
6.  Do not modify unrelated modules.
7.  If you think additional work is required, explain it first instead
    of implementing it.

------------------------------------------------------------------------

# REVIEW REPORT (REQUIRED BEFORE CODING)

Produce the following sections **before generating code**:

## Existing Project Structure

Summarize the current backend structure.

## Files to Modify

For each file include: - File path - Reason for modification

## Files to Create

For each file include: - File path - Purpose

## Files Left Unchanged

List all intentionally untouched files.

## Dependencies

List imports, packages, and modules affected.

## Risks / Assumptions

Document any assumptions.

**Wait for approval before generating code.**

------------------------------------------------------------------------

# CODING STANDARDS

-   Python 3.11
-   FastAPI
-   SQLAlchemy 2.x (Async ORM)
-   Pydantic v2
-   Alembic
-   PostgreSQL
-   Type hints everywhere
-   Clean architecture
-   Complete files only (no snippets)

------------------------------------------------------------------------

# ARCHITECTURAL RULES

-   Evidence-first architecture
-   Every Evidence references DocumentVersion
-   Repository pattern
-   Parser abstraction only

```{=html}
<!-- -->
```
    DocumentParser
        ↓
    DoclingParser
        ↓
    AzureParser (future)

-   No business logic coupled to Docling.
-   UMLS code only under `app/services/umls`.
-   Multiple embedding providers must be supported.
-   ICH E3 represented as structured data.

------------------------------------------------------------------------

# OUTPUT FORMAT

For every file provide:

-   File path
-   Purpose
-   Dependencies
-   Complete source code

After all files provide:

-   Summary
-   Files created
-   Files modified
-   Database changes
-   Migration required
-   Testing required
-   Manual validation steps

------------------------------------------------------------------------

# TASK

Implement **ONLY** the Core Infrastructure.

## Scope

-   Review existing backend
-   Base SQLAlchemy model
-   UUID mixin
-   Timestamp mixin
-   Common ORM mixins
-   Shared metadata
-   Common database utilities
-   Shared ORM infrastructure
-   Alembic compatibility

## Do NOT implement

-   Study
-   Document
-   DocumentVersion
-   ProcessingJob
-   Evidence
-   Lookup tables
-   Repositories
-   APIs
-   Business services

------------------------------------------------------------------------

# ACCEPTANCE CRITERIA

-   Production-ready foundation
-   Async SQLAlchemy compatible
-   Alembic compatible
-   Extensible for future milestones
-   No unrelated code modified
-   Fully aligned with FRS, TDS and DDS v2.0
