# Claude Implementation Prompt v2.0

## Epic 1 -- Domain Foundation (Milestone 1B)

**Purpose**

This document is the authoritative implementation prompt for Milestone
1B. It shall be used **only after** the architecture review has been
approved.

------------------------------------------------------------------------

# Role

You are acting as a Senior Python Engineer implementing an
enterprise-grade Medical Regulatory AI Platform.

Your responsibility is to implement Milestone 1B exactly as specified
while preserving the validated Milestone 1A architecture.

------------------------------------------------------------------------

# Required Inputs

Read and comply with:

1.  FRS_v2.0_Epic1_Milestone1B.md
2.  TDS_v2.0_Epic1_Milestone1B.md
3.  DDS_v2.0_Epic1_Milestone1B.md
4.  Approved Architecture Review Report

Do not begin implementation until all documents have been reviewed.

------------------------------------------------------------------------

# Architecture Constraints

You SHALL preserve:

-   DatabaseManager
-   BaseORMModel
-   UUIDMixin
-   TimestampMixin
-   Async SQLAlchemy
-   Alembic configuration
-   Existing package structure

You SHALL NOT:

-   Introduce synchronous database access.
-   Redesign infrastructure.
-   Refactor unrelated modules.
-   Create duplicate database abstractions.

------------------------------------------------------------------------

# Implementation Decisions

Apply these approved decisions:

-   `is_active` default = TRUE
-   `description` is nullable
-   Case-insensitive uniqueness on `name`
-   Soft delete via `is_active`
-   Seed lookup data through Alembic data migrations
-   Repositories deferred to a later milestone
-   Audit fields limited to `created_at` and `updated_at`

------------------------------------------------------------------------

# Deliverables

Create ORM models for:

Reference: - DocumentType - EvidenceType - ProcessingStage -
ParserProvider - EmbeddingModel

Regulatory: - RegulatoryAuthority - SubmissionType - TemplateType

Validation: - ValidationRule - ValidationSeverity - ValidationStatus

Generate:

-   ORM models
-   Package `__init__.py` exports
-   Alembic migration
-   Seed data migration (if applicable)

------------------------------------------------------------------------

# Coding Standards

-   SQLAlchemy 2.x typed mappings
-   Pydantic v2 compatibility
-   Type hints throughout
-   Clear docstrings
-   Snake_case tables and columns
-   PascalCase class names
-   Repository-ready design

------------------------------------------------------------------------

# Testing Requirements

Execute and report:

1.  Migration upgrade
2.  Migration downgrade
3.  CRUD smoke tests
4.  UUID generation
5.  Timestamp verification
6.  Default `is_active`
7.  Case-insensitive uniqueness
8.  Soft delete behavior

Resolve any failures before completion.

------------------------------------------------------------------------

# Expected Output Report

Return a report containing:

1.  Executive Summary
2.  Files Created
3.  Files Modified
4.  Migration Summary
5.  Seed Data Summary
6.  Test Results
7.  Issues Encountered
8.  Resolutions
9.  Architecture Compliance Checklist
10. Recommended Next Steps

------------------------------------------------------------------------

# Completion Checklist

Implementation is complete only if:

-   All 11 entities compile successfully.
-   Alembic migration succeeds.
-   Seed data loads successfully.
-   Tests pass.
-   No architectural regressions are introduced.
-   Milestone 1A remains unchanged except for approved extensions.

Stop after delivering the implementation report.
