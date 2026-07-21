# Epic 1 -- Milestone 1C

# Technical Design Specification (TDS)

**Project:** Medical Regulatory AI Platform\
**Epic:** Evidence Acquisition Foundation\
**Milestone:** 1C -- Document Registry & Lifecycle Management\
**Version:** 1.0

------------------------------------------------------------------------

# 1. Purpose

This document defines the technical architecture for Milestone 1C. It
describes the services, domain model, APIs, repositories, validation
flow and integration points required to implement the Document Registry
and Template Registry.

------------------------------------------------------------------------

# 2. Architectural Goals

-   Extend the Milestone 1A infrastructure without breaking
    compatibility.
-   Reuse Milestone 1B lookup entities.
-   Introduce business entities while keeping services loosely coupled.
-   Prepare for Evidence Extraction (1F) and AI Writer (future).
-   Maintain clean architecture and repository pattern.

------------------------------------------------------------------------

# 3. Domain Overview

    Document Governance Domain
    │
    ├── Document Registry
    ├── Document Versioning
    ├── Template Registry
    └── Document–Template Association

The Document Governance domain is responsible for identity, lifecycle,
versioning and regulatory structure.

------------------------------------------------------------------------

# 4. Major Components

## 4.1 Document Registry

Responsibilities: - Register documents - Manage lifecycle - Store
metadata - Maintain audit information

## 4.2 Version Manager

Responsibilities: - Create new versions - Track current version -
Preserve history - Prevent conflicting active versions

## 4.3 Template Registry

Responsibilities: - Register regulatory templates - Maintain template
versions - Maintain section hierarchy - Support future regulatory
standards

## 4.4 Metadata Manager

Uses Milestone 1B reference tables.

Responsible for validating:

-   Document Type
-   Regulatory Authority
-   Submission Type
-   Template Type
-   Processing Stage

------------------------------------------------------------------------

# 5. Service Layer

Proposed services:

-   DocumentService
-   DocumentVersionService
-   TemplateService
-   TemplateSectionService
-   MetadataValidationService

Each service owns business rules only.

Persistence remains inside repositories.

------------------------------------------------------------------------

# 6. Repository Layer

Repositories:

-   DocumentRepository
-   DocumentVersionRepository
-   TemplateRepository
-   TemplateSectionRepository

Responsibilities:

-   CRUD
-   Pagination
-   Soft delete
-   Version lookup
-   Relationship queries

------------------------------------------------------------------------

# 7. API Design

## Document APIs

POST /documents

GET /documents/{id}

PUT /documents/{id}

DELETE /documents/{id}

GET /documents

------------------------------------------------------------------------

## Version APIs

POST /documents/{id}/versions

GET /documents/{id}/versions

GET /documents/{id}/current-version

------------------------------------------------------------------------

## Template APIs

POST /templates

GET /templates

GET /templates/{id}

PUT /templates/{id}

DELETE /templates/{id}

------------------------------------------------------------------------

## Template Section APIs

POST /templates/{id}/sections

GET /templates/{id}/sections

PUT /template-sections/{id}

DELETE /template-sections/{id}

------------------------------------------------------------------------

# 8. Validation Flow

Upload Request

↓

Metadata Validation

↓

Template Validation

↓

Business Rule Validation

↓

Repository

↓

Database

------------------------------------------------------------------------

# 9. Folder Impact

backend/

document_registry/

    api/

    services/

    repositories/

    schemas/

    models/

    validators/

template_registry/

    api/

    services/

    repositories/

    schemas/

    models/

------------------------------------------------------------------------

# 10. Integration with Previous Milestones

## Milestone 1A

-   DatabaseManager
-   AsyncSession
-   BaseORMModel
-   UUIDMixin
-   TimestampMixin
-   Alembic

## Milestone 1B

Lookup entities reused:

-   DocumentType
-   RegulatoryAuthority
-   SubmissionType
-   TemplateType
-   ProcessingStage
-   ParserProvider
-   ValidationStatus

------------------------------------------------------------------------

# 11. Future Integration

Milestone 1D - Evidence Canonical Model

Milestone 1E - Parser Framework

Milestone 1F - Evidence Extraction - UMLS enrichment

Future Epics - AI Medical Writer - Quality Review - Reviewer Copilot -
Submission Manager

------------------------------------------------------------------------

# 12. Error Handling

Examples:

-   Duplicate checksum
-   Invalid metadata reference
-   Missing template
-   Multiple active versions
-   Invalid lifecycle transition

Errors shall return standardized API responses.

------------------------------------------------------------------------

# 13. Security

-   Authentication through platform identity provider.
-   Authorization via role-based access.
-   Audit every create/update/delete.
-   Soft delete only.
-   Immutable historical versions.

------------------------------------------------------------------------

# 14. Performance

-   Async database operations.
-   Indexed UUID lookups.
-   Indexed template lookups.
-   Optimized version queries.
-   Pagination for list APIs.

------------------------------------------------------------------------

# 15. Acceptance Criteria

The implementation shall:

-   Register documents.
-   Register templates.
-   Associate templates with documents.
-   Maintain version history.
-   Validate metadata.
-   Preserve audit information.
-   Remain fully compatible with Milestones 1A and 1B.

------------------------------------------------------------------------

# 16. Conclusion

Milestone 1C establishes the Document Governance domain, introducing
Document Registry, Version Management and Template Registry as the
foundation for all downstream evidence processing, semantic enrichment,
AI-assisted writing and regulatory quality workflows.

**Next Document:** Database Design Specification (DDS)
