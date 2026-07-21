# Epic 1 -- Milestone 1C

# Database Design Specification (DDS) -- RC1

**Project:** Medical Regulatory AI Platform\
**Epic:** Evidence Acquisition Foundation\
**Milestone:** 1C -- Document Registry & Lifecycle Management

> **Release Candidate 1 (RC1):** Updated after architecture review.

------------------------------------------------------------------------

# 1. Purpose

This document defines the logical database design for the Document
Governance domain. It extends the Milestone 1B metadata platform with
business entities while preserving complete backward compatibility.

------------------------------------------------------------------------

# 2. Design Principles

-   Preserve Milestones 1A and 1B.
-   Separate lookup entities from business entities.
-   Maintain immutable document history.
-   Support regulatory traceability.
-   Support soft delete.
-   Prepare for Evidence, UMLS and AI workflows.
-   Avoid future schema redesign.

------------------------------------------------------------------------

# 3. Database Architecture

    Lookup Metadata (1B)
            │
            ▼
    Document Governance (1C)

    ├── Document
    ├── DocumentVersion
    ├── Template
    └── TemplateSection

------------------------------------------------------------------------

# 4. Existing Schema Impact

The following entities are reused without modification:

-   DocumentType
-   RegulatoryAuthority
-   SubmissionType
-   TemplateType
-   ProcessingStage
-   ValidationStatus
-   ValidationRule
-   ValidationSeverity
-   ParserProvider
-   EvidenceType

These remain enterprise lookup tables.

------------------------------------------------------------------------

# 5. Business Entities

## 5.1 Document

Purpose

Represents the logical regulatory document.

Attributes

-   UUID
-   DocumentNumber
-   Title
-   Description
-   DocumentTypeId
-   SubmissionTypeId
-   RegulatoryAuthorityId
-   **TemplateId (NEW)**
-   ProcessingStageId
-   ValidationStatusId
-   CurrentVersionId
-   CreatedBy
-   UpdatedBy
-   CreatedAt
-   UpdatedAt
-   IsDeleted

Business Rule

Every Document shall reference exactly one active Template.

------------------------------------------------------------------------

## 5.2 DocumentVersion

Purpose

Immutable uploaded version.

Attributes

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

Business Rule

Only one version may be marked as current.

------------------------------------------------------------------------

## 5.3 Template

Purpose

Approved regulatory template.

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

Defines document structure.

Attributes

-   UUID
-   TemplateId
-   ParentSectionId
-   SectionNumber
-   SectionTitle
-   DisplayOrder
-   RequiredFlag
-   ExpectedEvidenceTypeId (Future)

Business Rule

Maximum supported hierarchy:

Part → Chapter → Section → Subsection

(Validated in service layer.)

------------------------------------------------------------------------

# 6. Entity Relationships

One Template → Many Documents

One Document → Many DocumentVersions

One Template → Many TemplateSections

Document references:

-   DocumentType
-   SubmissionType
-   RegulatoryAuthority
-   Template
-   ProcessingStage
-   ValidationStatus

------------------------------------------------------------------------

# 7. Foreign Keys

Document

-   document_type_id
-   submission_type_id
-   regulatory_authority_id
-   **template_id**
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

# 8. Constraints

-   One active document version.
-   One active template per document.
-   Historical versions immutable.
-   SHA256 checksum unique.
-   Parent section belongs to same template.
-   Template hierarchy limited to four levels (business rule).
-   Soft delete only.

------------------------------------------------------------------------

# 9. Index Strategy

Primary

-   UUID
-   DocumentNumber

Search

-   DocumentTypeId
-   SubmissionTypeId
-   RegulatoryAuthorityId
-   TemplateId
-   ProcessingStageId

Composite

-   (DocumentTypeId, ProcessingStageId)
-   (RegulatoryAuthorityId, SubmissionTypeId)

Future

-   EvidenceId
-   UMLS CUI

------------------------------------------------------------------------

# 10. Soft Delete Strategy

Soft deleting a Document:

-   Marks Document as deleted.
-   Soft deletes all DocumentVersions.
-   Preserves historical audit records.

Templates are never hard deleted.

Repositories exclude deleted records by default.

------------------------------------------------------------------------

# 11. Audit Strategy

All business entities contain:

-   CreatedBy
-   UpdatedBy
-   CreatedAt
-   UpdatedAt
-   IsDeleted

Historical versions remain immutable.

------------------------------------------------------------------------

# 12. Migration Strategy

1.  Create Document
2.  Create DocumentVersion
3.  Create Template
4.  Create TemplateSection
5.  Add foreign keys
6.  Create indexes
7.  Seed templates

------------------------------------------------------------------------

# 13. Seed Data

Initial templates:

-   ICH E3 CSR
-   Clinical Protocol
-   SAP
-   Investigator Brochure
-   Patient Narrative

------------------------------------------------------------------------

# 14. Future Integration

DocumentVersion → Evidence (1D)

Evidence → UMLS (1F)

Evidence → Knowledge Graph

Knowledge Graph → AI Writer

------------------------------------------------------------------------

# 15. Acceptance Criteria

Implementation is complete when:

-   Schema deployed.
-   Foreign keys validated.
-   Template relationship validated.
-   Indexes created.
-   Seed data loaded.
-   Backward compatibility with 1A/1B confirmed.

------------------------------------------------------------------------

# 16. Conclusion

RC1 incorporates all approved architecture review recommendations. The
schema is stable, extensible and implementation-ready, providing the
foundation for subsequent evidence-centric and AI-enabled capabilities.
