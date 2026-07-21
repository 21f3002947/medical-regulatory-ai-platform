# Epic 1 -- Milestone 1C

# Database Design Specification (DDS)

**Project:** Medical Regulatory AI Platform\
**Epic:** Evidence Acquisition Foundation\
**Milestone:** 1C -- Document Registry & Lifecycle Management\
**Version:** 1.0

------------------------------------------------------------------------

# 1. Purpose

This Database Design Specification defines the logical database
architecture for the Document Governance domain introduced in Milestone
1C.

The objective is to extend the metadata platform created in Milestone 1B
by introducing business entities while preserving backward
compatibility.

------------------------------------------------------------------------

# 2. Design Principles

-   Extend Milestone 1B without breaking existing schemas.
-   Separate business entities from lookup entities.
-   Support immutable version history.
-   Preserve auditability.
-   Enable future Evidence, UMLS and AI integrations.
-   Follow normalization principles.
-   Support soft delete.

------------------------------------------------------------------------

# 3. Database Architecture

    Reference Metadata (1B)
            │
            │
            ▼
    Document Governance (1C)
            │
     ┌──────┼─────────┐
     │      │         │
     ▼      ▼         ▼
    Document Version Template
                    │
                    ▼
            TemplateSection

------------------------------------------------------------------------

# 4. Existing Schema Impact

## Reused Without Modification

-   DocumentType
-   RegulatoryAuthority
-   SubmissionType
-   TemplateType
-   ProcessingStage
-   ParserProvider
-   ValidationStatus
-   ValidationRule
-   ValidationSeverity
-   EvidenceType

These remain lookup/reference entities.

------------------------------------------------------------------------

# 5. New Business Entities

## 5.1 Document

Purpose

Represents the logical medical document.

Major attributes

-   UUID
-   Document Number
-   Title
-   Description
-   DocumentTypeId
-   RegulatoryAuthorityId
-   SubmissionTypeId
-   CurrentVersionId
-   ProcessingStageId
-   ValidationStatusId
-   Status
-   CreatedBy
-   UpdatedBy
-   CreatedAt
-   UpdatedAt
-   IsDeleted

------------------------------------------------------------------------

## 5.2 DocumentVersion

Purpose

Represents immutable versions of a document.

Major attributes

-   UUID
-   DocumentId
-   VersionNumber
-   OriginalFilename
-   StorageFilename
-   BlobLocation
-   MimeType
-   FileSize
-   SHA256Checksum
-   UploadedBy
-   UploadedAt
-   IsCurrentVersion

------------------------------------------------------------------------

## 5.3 Template

Purpose

Stores approved regulatory document templates.

Examples

-   ICH E3 CSR
-   Protocol
-   SAP
-   Investigator Brochure
-   Patient Narrative

Attributes

-   UUID
-   TemplateName
-   TemplateVersion
-   TemplateTypeId
-   RegulatoryAuthorityId
-   Description
-   ActiveFlag

------------------------------------------------------------------------

## 5.4 TemplateSection

Purpose

Stores structural hierarchy only.

Attributes

-   UUID
-   TemplateId
-   ParentSectionId
-   SectionNumber
-   SectionTitle
-   DisplayOrder
-   RequiredFlag
-   ExpectedEvidenceTypeId (Future)
-   ActiveFlag

------------------------------------------------------------------------

# 6. Entity Relationships

Document

→ DocumentType

→ SubmissionType

→ RegulatoryAuthority

→ ProcessingStage

→ ValidationStatus

↓

DocumentVersion

↓

Template

↓

TemplateSection

One Document

→ Many Versions

One Template

→ Many Documents

One Template

→ Many Sections

------------------------------------------------------------------------

# 7. Foreign Keys

Document

-   document_type_id
-   submission_type_id
-   regulatory_authority_id
-   processing_stage_id
-   validation_status_id
-   current_version_id

DocumentVersion

-   document_id

Template

-   template_type_id
-   regulatory_authority_id

TemplateSection

-   template_id
-   parent_section_id

------------------------------------------------------------------------

# 8. Index Strategy

Primary indexes

-   UUID
-   Document Number
-   Version Number

Search indexes

-   Document Type
-   Submission Type
-   Regulatory Authority
-   Processing Stage
-   Template Name

Future indexes

-   EvidenceId
-   UMLS CUI
-   Knowledge Graph Node

------------------------------------------------------------------------

# 9. Constraints

-   One active document version.
-   One template version active.
-   Immutable historical versions.
-   Unique checksum.
-   Soft delete only.
-   Parent section must belong to same template.

------------------------------------------------------------------------

# 10. Audit Strategy

Every business entity contains

-   CreatedBy
-   UpdatedBy
-   CreatedAt
-   UpdatedAt
-   IsDeleted

Historical versions remain immutable.

------------------------------------------------------------------------

# 11. Future Integration

Milestone 1D

DocumentVersion

↓

Evidence

Milestone 1F

Evidence

↓

UMLS Concepts

Future

Evidence

↓

Knowledge Graph

↓

Hybrid Search

↓

AI Writer

------------------------------------------------------------------------

# 12. Migration Strategy

Migration 1

Create Document

Migration 2

Create DocumentVersion

Migration 3

Create Template

Migration 4

Create TemplateSection

Migration 5

Add foreign keys

Migration 6

Create indexes

Migration 7

Seed initial templates

------------------------------------------------------------------------

# 13. Seed Data

Templates

-   ICH E3 CSR
-   Clinical Protocol
-   SAP
-   Investigator Brochure
-   Patient Narrative

These will be seeded as reference templates.

------------------------------------------------------------------------

# 14. Acceptance Criteria

-   Tables created.
-   Relationships validated.
-   Foreign keys validated.
-   Indexes created.
-   Seed data loaded.
-   Existing Milestone 1A and 1B schema remains compatible.

------------------------------------------------------------------------

# 15. Schema Evolution Strategy

Milestone 1A

Infrastructure

↓

Milestone 1B

Lookup Metadata

↓

Milestone 1C

Document Governance

↓

Milestone 1D

Evidence Canonical Model

↓

Milestone 1E

Parser Framework

↓

Milestone 1F

Evidence Extraction & UMLS

No redesign should be required in future milestones.

------------------------------------------------------------------------

# 16. Conclusion

Milestone 1C introduces the core business entities of the Medical
Regulatory AI Platform while preserving the stability of Milestones 1A
and 1B. The schema establishes the Document Governance domain and
provides a scalable, extensible foundation for evidence management,
template-driven authoring, semantic enrichment, and enterprise
regulatory workflows.
