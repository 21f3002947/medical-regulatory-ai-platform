# Epic 1 -- Milestone 1C

# Architecture Review & Readiness Assessment

**Project:** Medical Regulatory AI Platform\
**Epic:** Evidence Acquisition Foundation\
**Milestone:** 1C -- Document Registry & Lifecycle Management\
**Version:** 1.0

------------------------------------------------------------------------

# 1. Purpose

This review validates the architectural readiness of Milestone 1C before
implementation. It confirms that the proposed design aligns with the
enterprise vision while remaining appropriately scoped for the MVP.

------------------------------------------------------------------------

# 2. Review Inputs

Reviewed artifacts:

-   Functional Requirements Specification (FRS)
-   Technical Design Specification (TDS)
-   Database Design Specification (DDS)
-   Milestone 1A implementation (Infrastructure)
-   Milestone 1B implementation (Metadata Platform)
-   SME discussions on Medical Writing and Regulatory workflows

------------------------------------------------------------------------

# 3. Architecture Summary

Milestone 1C introduces the **Document Governance Domain**.

Core capabilities:

-   Document Registry
-   Document Version Management
-   Template Registry
-   Template Section Hierarchy
-   Document--Template Association

These capabilities provide the authoritative source for every regulated
document entering the platform.

------------------------------------------------------------------------

# 4. Alignment with Previous Milestones

## Milestone 1A

Verified compatibility with:

-   Async SQLAlchemy
-   PostgreSQL
-   Alembic
-   BaseORMModel
-   UUIDMixin
-   TimestampMixin

No breaking changes required.

## Milestone 1B

Lookup entities are reused as reference data:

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

No schema redesign required.

------------------------------------------------------------------------

# 5. Architecture Decisions

## Approved

### AD-001

Reuse existing lookup entities from Milestone 1B.

### AD-002

Introduce Document as the primary business entity.

### AD-003

Maintain immutable DocumentVersion records.

### AD-004

Introduce Template Registry in the MVP.

### AD-005

Represent template structure using TemplateSection.

### AD-006

Associate every regulated document with an approved template.

### AD-007

Keep UMLS integration out of 1C and introduce it after Evidence
Extraction (1F).

### AD-008

Treat parsing and AI generation as downstream consumers of the Document
Registry.

------------------------------------------------------------------------

# 6. Risks Reviewed

  -----------------------------------------------------------------------
  Risk             Impact                Mitigation
  ---------------- --------------------- --------------------------------
  Duplicate        Medium                SHA-256 checksum validation
  uploads                                

  Version          High                  Single active version rule
  conflicts                              

  Metadata         Medium                FK validation using 1B lookup
  inconsistency                          tables

  Template         Medium                Template versioning
  evolution                              

  Future parser    Low                   Service abstraction
  changes                                
  -----------------------------------------------------------------------

------------------------------------------------------------------------

# 7. Design Validation Checklist

  Area                             Status
  -------------------------------- --------
  Backward compatibility with 1A   ✅
  Backward compatibility with 1B   ✅
  Clean architecture               ✅
  Repository pattern               ✅
  Async ready                      ✅
  Audit ready                      ✅
  Soft delete strategy             ✅
  Template Registry included       ✅
  Future Evidence integration      ✅
  UMLS integration point defined   ✅

------------------------------------------------------------------------

# 8. Readiness for Future Milestones

## Milestone 1D

DocumentVersion → Evidence Canonical Model

## Milestone 1E

Parser Framework consumes registered documents.

## Milestone 1F

Evidence Extraction enriches DocumentVersion output and performs UMLS
normalization.

Future Epics: - Knowledge & Search - AI Medical Writer - Quality
Review - Reviewer Copilot - Submission Manager

------------------------------------------------------------------------

# 9. Open Questions

Before implementation, confirm:

1.  Initial list of seeded templates (CSR, Protocol, SAP, IB, Patient
    Narrative).
2.  Naming convention for document numbers.
3.  Blob storage identifier strategy.
4.  Template version numbering strategy.
5.  Initial lifecycle states for MVP.

These can be finalized during implementation without changing the
architecture.

------------------------------------------------------------------------

# 10. Recommendation

**Architecture Status: APPROVED FOR IMPLEMENTATION**

The design satisfies the MVP objectives while providing a scalable
foundation for the evidence-centric Medical Regulatory AI Platform. The
introduction of the Template Registry in Milestone 1C significantly
strengthens future capabilities without increasing implementation
complexity beyond the MVP scope.

Next deliverables:

1.  Claude Architecture Review Prompt
2.  Claude Implementation Prompt
3.  Acceptance Test Plan
4.  Validation Checklist
