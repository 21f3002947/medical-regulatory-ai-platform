# Database Design Specification (DDS) v2.0

## Epic 1 -- Domain Foundation (Milestone 1B)

**Version:** 2.0\
**Status:** Approved Database Baseline

------------------------------------------------------------------------

# 1. Purpose

This document defines the logical database design for Milestone 1B.

Milestone 1B introduces enterprise reference data, regulatory metadata
and validation metadata while preserving the validated Milestone 1A
infrastructure.

------------------------------------------------------------------------

# 2. Design Principles

-   PostgreSQL
-   SQLAlchemy 2.x ORM
-   UUID primary keys
-   Automatic timestamps
-   Repository compatible
-   Async architecture
-   Forward compatible

------------------------------------------------------------------------

# 3. Existing Foundation

Reuse without modification:

-   BaseORMModel
-   UUIDMixin
-   TimestampMixin
-   DatabaseManager
-   Alembic
-   Async SQLAlchemy

------------------------------------------------------------------------

# 4. Schema Organization

Reference Metadata - document_type - evidence_type - processing_stage -
parser_provider - embedding_model

Regulatory Metadata - regulatory_authority - submission_type -
template_type

Validation Metadata - validation_rule - validation_severity -
validation_status

------------------------------------------------------------------------

# 5. Common Entity Standard

Every table shall contain:

  Column        Type           Required
  ------------- -------------- ----------
  id            UUID           Yes
  name          VARCHAR(100)   Yes
  description   TEXT           Optional
  is_active     BOOLEAN        Yes
  created_at    TIMESTAMP      Yes
  updated_at    TIMESTAMP      Yes

Unique constraint: - name

------------------------------------------------------------------------

# 6. Entity Definitions

## document_type

Purpose: Stores supported document categories.

Examples: - CSR - Protocol - SAP - IB

------------------------------------------------------------------------

## evidence_type

Purpose: Stores evidence classifications.

Examples: - Clinical - Regulatory - Literature - Statistical

------------------------------------------------------------------------

## processing_stage

Purpose: Tracks processing lifecycle.

Examples: - Uploaded - Parsed - Classified - Embedded

------------------------------------------------------------------------

## parser_provider

Purpose: Supported parser engines.

Examples: - Docling - Azure Document Intelligence

------------------------------------------------------------------------

## embedding_model

Purpose: Stores approved embedding models.

Examples: - text-embedding-3-large - BGE - Instructor

------------------------------------------------------------------------

## regulatory_authority

Purpose: Stores regulatory agencies.

Examples: - FDA - EMA - PMDA - MHRA

------------------------------------------------------------------------

## submission_type

Purpose: Stores submission classifications.

Examples: - NDA - BLA - IND - CTA

------------------------------------------------------------------------

## template_type

Purpose: Stores document templates.

Examples: - ICH E3 - Company Standard

------------------------------------------------------------------------

## validation_rule

Purpose: Defines quality validation rules.

Examples: - Missing Citation - Terminology Check - Numerical Consistency

------------------------------------------------------------------------

## validation_severity

Purpose: Defines severity.

Examples: - Critical - Major - Minor - Warning

------------------------------------------------------------------------

## validation_status

Purpose: Stores execution status.

Examples: - Pending - Passed - Failed - Waived

------------------------------------------------------------------------

# 7. Relationships

Current milestone: No foreign-key relationships.

Future milestones will reference these lookup tables.

------------------------------------------------------------------------

# 8. Index Strategy

Indexes:

-   PK(id)
-   UK(name)
-   IDX(is_active)

Future composite indexes will be introduced as business entities evolve.

------------------------------------------------------------------------

# 9. Naming Standards

Tables: snake_case

Columns: snake_case

Classes: PascalCase

Primary Key: id

Foreign Key: `<entity>`{=html}\_id

------------------------------------------------------------------------

# 10. Future Placeholder Tables

Reserved for future milestones:

-   study
-   document
-   document_version
-   evidence
-   evidence_metadata
-   medical_concept
-   evidence_medical_concept
-   validation_result
-   generated_content
-   generated_content_evidence

------------------------------------------------------------------------

# 11. Migration Strategy

-   One Alembic migration
-   Non-destructive migration
-   Upgrade/Downgrade supported
-   Naming conventions preserved

------------------------------------------------------------------------

# 12. CRUD Ownership

Platform Administrator: - Reference tables - Regulatory metadata -
Validation metadata

Future modules consume these tables in read-only mode.

------------------------------------------------------------------------

# 13. Exit Criteria

-   ORM models implemented
-   Migration succeeds
-   CRUD verified
-   Naming standards followed
-   Architecture compatible with Milestone 1A

------------------------------------------------------------------------

# 14. Implementation Constraints

Claude SHALL NOT:

-   redesign schema
-   remove UUID strategy
-   remove timestamps
-   change DatabaseManager
-   introduce synchronous ORM
-   hardcode lookup values

This DDS is the authoritative database design baseline for Milestone 1B.
