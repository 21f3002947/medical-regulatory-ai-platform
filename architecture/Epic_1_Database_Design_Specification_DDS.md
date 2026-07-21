**Epic 1 - Database Design Specification (DDS) v2.0**

**Medical Regulatory AI Platform\
Production-Ready Database Blueprint**

# 1. Purpose

DDS v2.0 refines the Epic 1 schema into a production-ready, normalized
design intended to remain stable across future epics. It minimizes
future schema changes while supporting Docling today and Azure services
later.

# 2. Design Principles

-   Evidence-first architecture

-   UUID primary keys

-   Immutable document versions

-   Lookup tables instead of free-text enums where extensibility is
    expected

-   Complete provenance and auditability

-   Soft delete support where applicable

-   UTC timestamps

-   Provider abstraction for parser, storage, and embedding models

# 3. Core Entity Groups

## Reference / Lookup Tables

-   DocumentType

-   EvidenceType

-   ProcessingStage

-   ParserProvider

-   EmbeddingModel

-   CSRTemplate

-   CSRSectionMaster

## Business Entities

-   Study

-   Document

-   DocumentVersion

-   ProcessingJob

-   Evidence

## Knowledge Entities

-   MedicalConcept

-   EvidenceMedicalConcept

-   EvidenceCSRSection

## AI Entities

-   EvidenceEmbedding

## Governance

-   AuditLog

# 4. Recommended Tables

## Study

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  study_id                            See ORM implementation

  protocol_number                     See ORM implementation

  study_title                         See ORM implementation

  sponsor                             See ORM implementation

  phase                               See ORM implementation

  therapeutic_area                    See ORM implementation

  status                              See ORM implementation
  -----------------------------------------------------------------------

## DocumentType

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  document_type_id                    See ORM implementation

  code                                See ORM implementation

  name                                See ORM implementation

  description                         See ORM implementation

  is_active                           See ORM implementation
  -----------------------------------------------------------------------

## Document

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  document_id                         See ORM implementation

  study_id                            See ORM implementation

  document_type_id                    See ORM implementation

  filename                            See ORM implementation

  current_version                     See ORM implementation

  status                              See ORM implementation
  -----------------------------------------------------------------------

## DocumentVersion

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  version_id                          See ORM implementation

  document_id                         See ORM implementation

  version_number                      See ORM implementation

  storage_path                        See ORM implementation

  checksum                            See ORM implementation

  parser_provider_id                  See ORM implementation

  parser_version                      See ORM implementation
  -----------------------------------------------------------------------

## ParserProvider

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  parser_provider_id                  See ORM implementation

  name                                See ORM implementation

  version                             See ORM implementation

  provider_type                       See ORM implementation
  -----------------------------------------------------------------------

## ProcessingStage

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  processing_stage_id                 See ORM implementation

  code                                See ORM implementation

  display_name                        See ORM implementation

  sequence                            See ORM implementation
  -----------------------------------------------------------------------

## ProcessingJob

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  job_id                              See ORM implementation

  version_id                          See ORM implementation

  processing_stage_id                 See ORM implementation

  status                              See ORM implementation

  started_at                          See ORM implementation

  completed_at                        See ORM implementation

  error_message                       See ORM implementation
  -----------------------------------------------------------------------

## EvidenceType

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  evidence_type_id                    See ORM implementation

  code                                See ORM implementation

  name                                See ORM implementation

  category                            See ORM implementation
  -----------------------------------------------------------------------

## Evidence

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  evidence_id                         See ORM implementation

  version_id                          See ORM implementation

  evidence_type_id                    See ORM implementation

  page_number                         See ORM implementation

  section_title                       See ORM implementation

  source_text                         See ORM implementation

  normalized_text                     See ORM implementation

  confidence                          See ORM implementation
  -----------------------------------------------------------------------

## MedicalConcept

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  medical_concept_id                  See ORM implementation

  cui                                 See ORM implementation

  preferred_term                      See ORM implementation

  semantic_type                       See ORM implementation

  source                              See ORM implementation
  -----------------------------------------------------------------------

## EvidenceMedicalConcept

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  mapping_id                          See ORM implementation

  evidence_id                         See ORM implementation

  medical_concept_id                  See ORM implementation

  confidence                          See ORM implementation
  -----------------------------------------------------------------------

## CSRTemplate

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  template_id                         See ORM implementation

  name                                See ORM implementation

  version                             See ORM implementation
  -----------------------------------------------------------------------

## CSRSectionMaster

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  csr_section_id                      See ORM implementation

  template_id                         See ORM implementation

  section_code                        See ORM implementation

  section_title                       See ORM implementation

  parent_section                      See ORM implementation
  -----------------------------------------------------------------------

## EvidenceCSRSection

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  mapping_id                          See ORM implementation

  evidence_id                         See ORM implementation

  csr_section_id                      See ORM implementation

  confidence                          See ORM implementation
  -----------------------------------------------------------------------

## EmbeddingModel

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  embedding_model_id                  See ORM implementation

  provider                            See ORM implementation

  model_name                          See ORM implementation

  dimensions                          See ORM implementation

  version                             See ORM implementation
  -----------------------------------------------------------------------

## EvidenceEmbedding

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  embedding_id                        See ORM implementation

  evidence_id                         See ORM implementation

  embedding_model_id                  See ORM implementation

  embedding_vector                    See ORM implementation

  created_at                          See ORM implementation
  -----------------------------------------------------------------------

## AuditLog

  -----------------------------------------------------------------------
  Column                              Notes
  ----------------------------------- -----------------------------------
  audit_id                            See ORM implementation

  entity_name                         See ORM implementation

  entity_id                           See ORM implementation

  action                              See ORM implementation

  performed_by                        See ORM implementation

  timestamp                           See ORM implementation
  -----------------------------------------------------------------------

# 5. Relationship Summary

-   Study 1 -\> N Document

-   DocumentType 1 -\> N Document

-   Document 1 -\> N DocumentVersion

-   ParserProvider 1 -\> N DocumentVersion

-   DocumentVersion 1 -\> N ProcessingJob

-   ProcessingStage 1 -\> N ProcessingJob

-   DocumentVersion 1 -\> N Evidence

-   EvidenceType 1 -\> N Evidence

-   Evidence N \<-\> N MedicalConcept (via EvidenceMedicalConcept)

-   Evidence N \<-\> N CSRSectionMaster (via EvidenceCSRSection)

-   EmbeddingModel 1 -\> N EvidenceEmbedding

-   Evidence 1 -\> N EvidenceEmbedding

# 6. Index Strategy

-   Unique: protocol_number

-   Unique: checksum

-   Index: document_type_id

-   Index: evidence_type_id

-   Index: CUI

-   Index: csr_section_id

-   Index: processing_stage_id

-   GIN/HNSW index on embedding vector (production)

# 7. Why DDS v2.0

-   Normalizes configurable values into lookup tables.

-   Supports multiple parser providers without schema changes.

-   Supports multiple embedding models and future re-embedding.

-   Supports multiple ICH templates and versions.

-   Supports richer evidence classification for downstream drafting, QC,
    and retrieval.

# 8. Implementation Order

1\. Create lookup tables

2\. Create business entities

3\. Create junction/mapping tables

4\. Create embedding tables

5\. Create audit tables

6\. Generate Alembic migration

7\. Seed lookup/reference data (DocumentType, EvidenceType,
ProcessingStage, ParserProvider, CSRTemplate, CSRSectionMaster,
EmbeddingModel)

# 9. Seed Data Recommendations

-   DocumentType: CSR, Protocol, SAP, TLF, IB, Medical Monitoring Report

-   EvidenceType: Objective, Endpoint, Inclusion Criteria, Exclusion
    Criteria, Adverse Event, Serious Adverse Event, Lab Result, Efficacy
    Result, Safety Finding, Protocol Deviation, Demographics

-   ProcessingStage: Uploaded, Stored, Parsed, Metadata Extracted,
    Evidence Extracted, UMLS Complete, CSR Classified, Embedded,
    Completed, Failed

-   ParserProvider: Docling, Azure AI Document Intelligence

-   EmbeddingModel: sentence-transformers (MVP), Azure OpenAI (future)
