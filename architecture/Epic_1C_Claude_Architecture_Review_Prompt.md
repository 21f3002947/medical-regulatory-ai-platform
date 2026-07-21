# Epic 1 -- Milestone 1C

# Claude Architecture Review Prompt

**Project:** Medical Regulatory AI Platform\
**Epic:** Epic 1 -- Evidence Acquisition Foundation\
**Milestone:** 1C -- Document Registry & Lifecycle Management

------------------------------------------------------------------------

# Objective

You are acting as a **Senior Enterprise Solution Architect**.

Your responsibility is to perform an **architecture review only**.

**Do NOT implement any code.**

------------------------------------------------------------------------

# Current Project Status

## Completed

### Milestone 1A

-   Infrastructure
-   Async SQLAlchemy
-   PostgreSQL
-   Alembic
-   UUID/Timestamp Mixins

### Milestone 1B

-   Metadata Platform
-   Regulatory Lookup Tables
-   Validation Metadata
-   Processing Metadata

Both milestones are implemented, tested and accepted.

------------------------------------------------------------------------

## Milestone 1C (Design Complete)

Architecture documents available:

1.  Functional Requirements Specification (FRS)
2.  Technical Design Specification (TDS)
3.  Database Design Specification (DDS)
4.  Architecture Review

Milestone 1C introduces the Document Governance domain.

Core entities:

-   Document
-   DocumentVersion
-   Template
-   TemplateSection

Core capabilities:

-   Document Registry
-   Version Management
-   Template Registry
-   Lifecycle Management
-   Auditability
-   Document-to-Template Association

------------------------------------------------------------------------

# Important Architecture Decisions

The following decisions are APPROVED and must NOT be redesigned.

-   Reuse Milestone 1A infrastructure.
-   Reuse Milestone 1B lookup entities.
-   Introduce business entities without modifying lookup schemas.
-   Template Registry is part of the MVP.
-   Template Registry stores structure only, not generated content.
-   Every regulated document references one approved template.
-   UMLS integration occurs after Evidence Extraction (Milestone 1F).
-   AI generation is outside the scope of Milestone 1C.

------------------------------------------------------------------------

# Review Scope

Please review:

## Domain Design

-   Business entity boundaries
-   Service boundaries
-   Repository boundaries

## Database Design

-   Relationships
-   Cardinality
-   Foreign keys
-   Constraints
-   Version strategy
-   Audit strategy

## API Design

-   REST endpoints
-   CRUD completeness
-   Separation of concerns

## Extensibility

Can this architecture support:

-   Evidence Canonical Model
-   Parser Framework
-   UMLS enrichment
-   AI Medical Writer
-   Quality Review
-   Reviewer Copilot

without major redesign?

------------------------------------------------------------------------

# Review Questions

1.  Are the proposed business entities sufficient?
2.  Are any important entities missing?
3.  Are the relationships correct?
4.  Are there hidden scalability issues?
5.  Are repository boundaries appropriate?
6.  Are service responsibilities well separated?
7.  Does the design follow Clean Architecture principles?
8.  Is the schema future-proof for later milestones?
9.  Is the Template Registry appropriately designed for the MVP?
10. Do you recommend any architectural improvements without expanding
    scope?

------------------------------------------------------------------------

# Constraints

Do NOT:

-   Generate code
-   Rewrite the architecture
-   Add unnecessary features
-   Introduce LLM functionality
-   Move UMLS into Milestone 1C
-   Remove the Template Registry
-   Break compatibility with Milestones 1A or 1B

------------------------------------------------------------------------

# Expected Output

Provide:

1.  Executive Summary
2.  Strengths
3.  Risks
4.  Improvement Suggestions
5.  Critical Issues (if any)
6.  Final Recommendation

Choose one:

-   APPROVED
-   APPROVED WITH MINOR CHANGES
-   REQUIRES ARCHITECTURE CHANGES

Support every recommendation with technical reasoning.
