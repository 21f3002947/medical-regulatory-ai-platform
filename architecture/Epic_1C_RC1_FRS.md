# Epic 1 -- Milestone 1C

# Functional Requirements Specification (FRS) -- RC1

**Project:** Medical Regulatory AI Platform\
**Epic:** Evidence Acquisition Foundation\
**Milestone:** 1C -- Document Registry & Lifecycle Management

> **Release Candidate 1 (RC1):** Updated after architecture review and
> approved recommendations.

------------------------------------------------------------------------

# 1. Purpose

Milestone 1C establishes the **Document Governance Domain**, providing
the authoritative registry for every regulated document entering the
platform.

The milestone introduces a **Template Registry** so every document is
governed by an approved regulatory template from the time it is
registered.

------------------------------------------------------------------------

# 2. Business Objectives

The platform shall:

-   Register every regulated document.
-   Maintain complete document version history.
-   Preserve auditability and regulatory traceability.
-   Associate every document with an approved regulatory template.
-   Support lifecycle governance.
-   Provide the foundation for Evidence Extraction, UMLS enrichment,
    AI-assisted writing and Quality Review.

------------------------------------------------------------------------

# 3. Scope

## In Scope

### Document Registry

-   Document registration
-   Version management
-   Lifecycle management
-   Business metadata
-   Technical metadata
-   Processing metadata
-   Audit metadata
-   Soft delete

### Template Registry

-   Template registration
-   Template version management
-   Template hierarchy
-   Template sections
-   Document-to-template association

## Out of Scope

-   OCR
-   Parsing
-   Evidence Extraction
-   UMLS normalization
-   Embedding generation
-   AI drafting
-   Quality Review

------------------------------------------------------------------------

# 4. Business Workflow

Upload

↓

Document Registration

↓

Template Association

↓

Metadata Validation

↓

Version Management

↓

Storage Registration

↓

Parser (Future)

↓

Evidence Extraction (Future)

↓

UMLS Enrichment (Future)

------------------------------------------------------------------------

# 5. Functional Requirements

## Document Registry

FR-001 Register a regulated document.

FR-002 Generate a globally unique document identifier.

FR-003 Capture business metadata.

FR-004 Capture technical metadata.

FR-005 Capture processing metadata.

FR-006 Maintain document lifecycle.

FR-007 Maintain immutable version history.

FR-008 Preserve audit trail.

**FR-009 Maintain controlled lifecycle transitions using approved
processing stages.**

## Template Registry

FR-020 Register regulatory templates.

FR-021 Maintain template versions.

FR-022 Maintain template section hierarchy.

FR-023 Associate every registered document with exactly one active
template.

FR-024 Support inactive templates.

FR-025 Preserve historical template versions.

FR-026 Support future regulatory templates without schema redesign.

------------------------------------------------------------------------

# 6. Initial Lifecycle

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

Failure path:

PROCESSING → FAILED

Lifecycle transitions shall be enforced by business services.

------------------------------------------------------------------------

# 7. Business Rules

-   Every document shall reference exactly one active regulatory
    template.
-   One document may contain many immutable versions.
-   One template may be reused by many documents.
-   Template Registry stores structural metadata only.
-   Duplicate uploads shall be detected using checksum validation.
-   Lifecycle transitions shall follow approved business rules.
-   Soft-deleted documents shall remain available for audit and
    compliance.

------------------------------------------------------------------------

# 8. Integration

## Milestone 1A

-   Infrastructure
-   Async SQLAlchemy
-   PostgreSQL
-   Alembic
-   UUID & Timestamp mixins

## Milestone 1B

-   DocumentType
-   RegulatoryAuthority
-   SubmissionType
-   TemplateType
-   ProcessingStage
-   ParserProvider
-   ValidationStatus

------------------------------------------------------------------------

# 9. Future Compatibility

The Document Registry serves as the authoritative source for:

-   Evidence Canonical Model
-   Parser Framework
-   Evidence Extraction
-   UMLS enrichment
-   Hybrid Search
-   AI Medical Writer
-   Quality Review
-   Reviewer Copilot

------------------------------------------------------------------------

# 10. Acceptance Criteria

Milestone 1C is accepted when:

-   Documents can be registered.
-   Templates can be registered.
-   Every document is linked to one active template.
-   Version history is maintained.
-   Lifecycle rules are enforced.
-   Audit information is preserved.
-   Existing Milestones 1A and 1B remain fully compatible.

------------------------------------------------------------------------

# 11. Traceability Matrix

  ----------------------------------------------------------------------------------------
  Requirement         Entity            Service                  Acceptance Test
  ------------------- ----------------- ------------------------ -------------------------
  Register Document   Document          DocumentService          AT-001

  Register Template   Template          TemplateService          AT-002

  Link Template       Document          DocumentService          AT-003

  Version Management  DocumentVersion   DocumentVersionService   AT-004

  Lifecycle           Document          DocumentService          AT-005

  Audit               Document          AuditService             AT-006
  ----------------------------------------------------------------------------------------

------------------------------------------------------------------------

# 12. Conclusion

Milestone 1C establishes the Document Governance domain as the
foundation for enterprise regulatory document management. The
architecture is designed to support downstream evidence-centric
workflows without requiring schema redesign in later milestones.

**Architecture Status:** Approved for Implementation (RC1)
