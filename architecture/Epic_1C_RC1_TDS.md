# Epic 1 -- Milestone 1C

# Technical Design Specification (TDS) -- RC1

**Project:** Medical Regulatory AI Platform\
**Epic:** Evidence Acquisition Foundation\
**Milestone:** 1C -- Document Registry & Lifecycle Management

> **Release Candidate 1 (RC1):** Updated after architecture review.

------------------------------------------------------------------------

# 1. Purpose

This document defines the implementation-ready technical architecture
for the Document Governance domain. It incorporates the approved
architecture review recommendations while remaining fully compatible
with Milestones 1A and 1B.

------------------------------------------------------------------------

# 2. Architecture Principles

-   Extend, never redesign, Milestones 1A and 1B.
-   Keep business logic inside services.
-   Keep persistence inside repositories.
-   Maintain immutable version history.
-   Support future Evidence, UMLS and AI workflows.
-   Follow Clean Architecture and Repository Pattern.

------------------------------------------------------------------------

# 3. Document Governance Domain

    Document Registry
          │
          ├── Document Lifecycle
          ├── Version Management
          ├── Template Registry
          └── Template Sections

------------------------------------------------------------------------

# 4. Major Components

## Document Registry

Responsibilities: - Register documents - Associate active template -
Manage lifecycle - Coordinate version creation - Maintain audit metadata

## Version Manager

Responsibilities: - Create immutable versions - Maintain current version
pointer - Validate checksum uniqueness - Preserve history

## Template Registry

Responsibilities: - Register templates - Maintain versions - Manage
section hierarchy - Provide structural definition only

## Metadata Validation

Validates lookup entities from Milestone 1B: - DocumentType -
SubmissionType - RegulatoryAuthority - TemplateType - ProcessingStage -
ValidationStatus

------------------------------------------------------------------------

# 5. Service Layer

## DocumentService

Responsibilities: - Register documents - Associate active template -
Validate metadata - Validate lifecycle transitions - Detect duplicate
uploads - Coordinate DocumentVersion creation

## DocumentVersionService

-   Create immutable versions
-   Maintain current version
-   Verify checksum uniqueness

## TemplateService

-   Register templates
-   Activate/deactivate templates
-   Validate template compatibility

## TemplateSectionService

-   Manage hierarchy
-   Validate maximum depth
-   Preserve section ordering

## MetadataValidationService

-   Validate lookup references
-   Validate business metadata

------------------------------------------------------------------------

# 6. Lifecycle State Machine

    DRAFT
      ↓
    REGISTERED
      ↓
    VALIDATING
      ↓
    PARSING
      ↓
    PROCESSING
      ↓
    COMPLETED

    Failure:
    PROCESSING → FAILED

Business Rules: - Only valid forward transitions. - No backward
transitions. - Transition validation belongs in DocumentService. -
ProcessingStage stores current state only.

------------------------------------------------------------------------

# 7. Repository Design

Repositories: - DocumentRepository - DocumentVersionRepository -
TemplateRepository - TemplateSectionRepository

Shared BaseRepository: - Default filter: is_deleted = false - Optional
include_deleted=True for audit - Pagination - CRUD - Relationship
queries

------------------------------------------------------------------------

# 8. API Design

Document: - POST /documents - GET /documents/{id} - PUT
/documents/{id} - DELETE /documents/{id} - GET /documents

Versions: - POST /documents/{id}/versions - GET
/documents/{id}/versions - GET /documents/{id}/current-version

Templates: - POST /templates - GET /templates - GET /templates/{id} -
PUT /templates/{id} - DELETE /templates/{id}

Sections: - POST /templates/{id}/sections - GET
/templates/{id}/sections - PUT /template-sections/{id} - DELETE
/template-sections/{id}

------------------------------------------------------------------------

# 9. Validation Flow

Upload → Metadata Validation → Template Validation → Lifecycle
Validation → Business Rules → Repository → Database

------------------------------------------------------------------------

# 10. Template Hierarchy

Recommended maximum depth:

1.  Part
2.  Chapter
3.  Section
4.  Subsection

Depth validation is enforced in the service layer, not the database.

------------------------------------------------------------------------

# 11. Error Handling

Standardized API responses for: - Duplicate checksum - Invalid
metadata - Invalid lifecycle transition - Missing active template -
Missing current version - Recursive template hierarchy - Multiple active
versions

------------------------------------------------------------------------

# 12. Security

-   Role-based authorization
-   Audit all create/update/delete
-   Soft delete only
-   Immutable history
-   Full traceability

------------------------------------------------------------------------

# 13. Performance

-   Async operations
-   Indexed UUID lookups
-   Optimized lifecycle queries
-   Pagination
-   Lazy relationship loading where appropriate

------------------------------------------------------------------------

# 14. Future Integration

Ready for: - Evidence Canonical Model (1D) - Parser Framework (1E) -
Evidence Extraction & UMLS (1F) - AI Medical Writer - Quality Review -
Reviewer Copilot

------------------------------------------------------------------------

# 15. Acceptance Criteria

Implementation shall: - Register documents - Associate one active
template - Enforce lifecycle rules - Maintain immutable versions -
Preserve audit trail - Remain backward compatible with 1A and 1B

------------------------------------------------------------------------

# 16. Conclusion

This RC1 TDS reflects the approved architecture review and provides the
definitive implementation blueprint for Milestone 1C.
