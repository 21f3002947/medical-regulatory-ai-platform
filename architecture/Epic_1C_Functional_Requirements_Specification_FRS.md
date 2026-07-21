# Epic 1 -- Milestone 1C

# Functional Requirements Specification (FRS) v1.1

**Project:** Medical Regulatory AI Platform\
**Epic:** Evidence Acquisition Foundation\
**Milestone:** 1C -- Document Registry & Lifecycle Management

> **Revision:** This version incorporates the Template Registry as a
> core MVP capability.

------------------------------------------------------------------------

# 1. Purpose

Milestone 1C establishes the enterprise Document Registry that governs
every regulated document entering the platform. It also introduces a
**Template Registry** so documents are associated with a regulatory
template from day one instead of relying on AI to infer structure later.

------------------------------------------------------------------------

# 2. Business Objectives

The platform shall:

-   Register every regulated document.
-   Maintain complete version history.
-   Preserve auditability.
-   Support regulatory traceability.
-   Associate documents with approved regulatory templates.
-   Provide the foundation for Evidence Extraction, UMLS enrichment, AI
    Writing and Quality Review.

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
-   Audit fields
-   Soft delete

### Template Registry (NEW)

-   Template registration
-   Template metadata
-   Template hierarchy
-   Template sections
-   Template version
-   Document-to-template association

## Out of Scope

-   OCR
-   Parsing
-   Evidence Extraction
-   UMLS normalization
-   Embeddings
-   AI Drafting
-   Quality Review

------------------------------------------------------------------------

# 4. Template Registry

The Template Registry stores the **structural definition** of regulated
documents.

It does **not** store generated document content.

Initial templates:

-   ICH E3 Clinical Study Report (CSR)
-   Clinical Protocol
-   Statistical Analysis Plan (SAP)
-   Investigator Brochure (IB)
-   Patient Narrative

Future templates:

-   CER
-   DSUR
-   PSUR/PBRER
-   Clinical Overview
-   Clinical Summary

Each template contains:

-   Template Name
-   Template Version
-   Regulatory Authority
-   Section Hierarchy
-   Section Number
-   Parent Section
-   Display Order
-   Active Flag

------------------------------------------------------------------------

# 5. Business Workflow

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

# 6. Functional Requirements

## Document Registry

FR-001 Register document.

FR-002 Generate UUID.

FR-003 Capture business metadata.

FR-004 Capture technical metadata.

FR-005 Capture processing metadata.

FR-006 Maintain lifecycle.

FR-007 Maintain version history.

FR-008 Preserve audit trail.

------------------------------------------------------------------------

## Template Registry

FR-020 Register templates.

FR-021 Maintain template versions.

FR-022 Maintain section hierarchy.

FR-023 Associate one template with every document.

FR-024 Support inactive templates.

FR-025 Preserve historical template versions.

FR-026 Support future regulatory templates without schema redesign.

------------------------------------------------------------------------

# 7. Business Rules

-   Every document references one template.
-   Historical template versions are immutable.
-   One document may have many document versions.
-   One template may be reused by many documents.
-   Template structure is metadata only.
-   Generated content is never stored in Template Registry.

------------------------------------------------------------------------

# 8. Integration

## Milestone 1A

-   Database infrastructure
-   Async SQLAlchemy
-   UUID
-   Alembic

## Milestone 1B

-   DocumentType
-   RegulatoryAuthority
-   SubmissionType
-   TemplateType
-   ProcessingStage
-   ParserProvider

------------------------------------------------------------------------

# 9. Future Integration

The design intentionally prepares for:

-   Evidence Canonical Model (1D)
-   Parser Framework (1E)
-   Evidence Extraction (1F)
-   UMLS enrichment
-   Hybrid Search
-   AI Medical Writer
-   Quality Review
-   Reviewer Copilot

------------------------------------------------------------------------

# 10. Acceptance Criteria

The milestone is accepted when:

-   Documents can be registered.
-   Templates can be registered.
-   Documents can be linked to templates.
-   Version history is maintained.
-   Lifecycle is maintained.
-   Audit information is preserved.
-   Existing Milestone 1A and 1B functionality remains compatible.

------------------------------------------------------------------------

# 11. Traceability Matrix

  Requirement          Entity             Service           Test
  -------------------- ------------------ ----------------- --------
  Register Document    Document           DocumentService   AT-001
  Register Template    Template           TemplateService   AT-002
  Link Template        DocumentTemplate   DocumentService   AT-003
  Version Management   DocumentVersion    VersionService    AT-004
  Audit                Document           AuditService      AT-005

------------------------------------------------------------------------

# 12. Conclusion

The Template Registry is considered a **core MVP capability**, not a
future enhancement. By introducing regulated document templates in
Milestone 1C, the platform gains structural awareness early while
keeping parsing, evidence extraction, and AI generation in later
milestones. This provides a stable architectural foundation for
enterprise medical writing workflows.

**Next Document:** Technical Design Specification (TDS)
