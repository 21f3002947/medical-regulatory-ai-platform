# Epic 1 -- Milestone 1C

# Claude Implementation Prompt -- RC1

**Role:** Senior Python Backend Engineer & Solution Architect

## Objective

Implement **Milestone 1C -- Document Registry & Lifecycle Management**
exactly as defined in the approved architecture documents.

This implementation **must not redesign** the architecture.

------------------------------------------------------------------------

# Authoritative Documents

Use these as the single source of truth:

1.  Epic_1C_FRS_RC1.md
2.  Epic_1C_TDS_RC1.md
3.  Epic_1C_DDS_RC1.md
4.  Epic_1C_Architecture_Review_RC1.md

If there is any ambiguity, follow the Architecture Review RC1.

------------------------------------------------------------------------

# Existing Foundation (Do Not Modify)

## Milestone 1A

-   DatabaseManager
-   Async SQLAlchemy
-   BaseORMModel
-   UUIDMixin
-   TimestampMixin
-   Alembic

## Milestone 1B

Reuse existing lookup entities: - DocumentType - RegulatoryAuthority -
SubmissionType - TemplateType - ProcessingStage - ValidationStatus -
ValidationRule - ValidationSeverity - ParserProvider - EvidenceType

Do **not** redesign or rename existing entities.

------------------------------------------------------------------------

# Implement

## ORM Models

-   Document
-   DocumentVersion
-   Template
-   TemplateSection

Implement relationships exactly as specified in DDS RC1, including
**template_id** on Document.

------------------------------------------------------------------------

## Repositories

Create: - BaseRepository - DocumentRepository -
DocumentVersionRepository - TemplateRepository -
TemplateSectionRepository

BaseRepository shall: - Exclude soft-deleted records by default -
Support include_deleted=True - Provide common CRUD and pagination

------------------------------------------------------------------------

## Services

Implement: - DocumentService - DocumentVersionService -
TemplateService - TemplateSectionService - MetadataValidationService

Business rules belong only in services.

------------------------------------------------------------------------

## Lifecycle

Implement the state machine:

DRAFT → REGISTERED → VALIDATING → PARSING → PROCESSING → COMPLETED

Failure: PROCESSING → FAILED

Reject invalid transitions.

------------------------------------------------------------------------

## Validation

Validate: - Lookup references - Active template - Duplicate checksum -
Current version uniqueness - Template hierarchy depth (max 4)

------------------------------------------------------------------------

## REST APIs

Documents: - POST /documents - GET /documents - GET /documents/{id} -
PUT /documents/{id} - DELETE /documents/{id}

Versions: - POST /documents/{id}/versions - GET /documents/{id}/versions

Templates: - CRUD

Template Sections: - CRUD

------------------------------------------------------------------------

## Alembic

Create migrations for: - Document - DocumentVersion - Template -
TemplateSection - Foreign keys - Indexes - Seed initial templates

------------------------------------------------------------------------

## Coding Standards

-   Python 3.12+
-   FastAPI
-   Async SQLAlchemy
-   Type hints
-   Pydantic v2
-   Repository Pattern
-   Clean Architecture
-   Comprehensive docstrings
-   Logging and exception handling

------------------------------------------------------------------------

## Do NOT

-   Add OCR
-   Add parser implementation
-   Add UMLS
-   Add AI generation
-   Change Milestone 1A or 1B schemas
-   Introduce unnecessary features

------------------------------------------------------------------------

## Deliverables

1.  ORM models
2.  Repositories
3.  Services
4.  API endpoints
5.  Alembic migrations
6.  Seed scripts
7.  Unit tests
8.  Integration tests
9.  Documentation updates

------------------------------------------------------------------------

## Completion Criteria

Implementation is complete only when:

-   All RC1 documents are satisfied.
-   Code passes linting and tests.
-   Backward compatibility is maintained.
-   Acceptance tests pass.
-   No architectural deviations exist.

If any proposed implementation differs from RC1, stop and explain the
reason before making the change.
