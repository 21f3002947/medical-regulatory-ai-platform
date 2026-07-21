**Epic 1 -- Technical Design Specification (TDS)**

**Medical Regulatory AI Platform\
Version 1.0**

# 1. Objective

Epic 1 builds the governed Evidence Foundation for the Medical
Regulatory AI Platform. It ingests regulated medical documents, parses
them using Docling, extracts evidence, enriches evidence with UMLS
terminology, classifies evidence using the ICH E3 CSR template,
generates embeddings, and stores everything with complete provenance.

# 2. High-Level Architecture

User\
↓\
Upload API (FastAPI)\
↓\
Storage Abstraction\
↓\
Docling Parser\
↓\
Evidence Canonical Model (ECM)\
↓\
Metadata Extraction\
↓\
Evidence Extraction\
↓\
UMLS Normalization\
↓\
ICH E3 Classification\
↓\
Embedding Generation\
↓\
PostgreSQL + pgvector

# 3. Module Architecture

  -----------------------------------------------------------------------
  Module                              Responsibility
  ----------------------------------- -----------------------------------
  Upload Service                      Validate upload and create
                                      document/version records

  Storage Service                     Store original documents behind a
                                      provider abstraction

  Parser Service                      Parse documents using Docling
                                      (Azure adapter later)

  Metadata Service                    Extract study and document metadata

  Evidence Service                    Create Evidence records from parsed
                                      content

  UMLS Service                        Normalize medical terminology

  Classification Service              Map evidence to ICH E3 CSR sections

  Embedding Service                   Generate and persist embeddings
  -----------------------------------------------------------------------

# 4. Canonical Processing Pipeline

Upload → Validation → Storage → Docling → Evidence Canonical Model →
Metadata Extraction → Evidence Extraction → UMLS Normalization → ICH E3
Classification → Embedding Generation → Evidence Repository

# 5. Core Domain Model

-   Study

-   Document

-   DocumentVersion

-   ProcessingJob

-   Evidence

-   MedicalConcept (UMLS)

-   CSRSection

-   EvidenceEmbedding

-   AuditLog

# 6. Initial Database Design

## Study

-   study_id (UUID)

-   protocol_number

-   study_title

-   sponsor

-   phase

-   therapeutic_area

-   status

## Document

-   document_id

-   study_id

-   document_type

-   filename

-   current_version

-   upload_status

## DocumentVersion

-   version_id

-   document_id

-   version_number

-   storage_path

-   checksum

-   parser_version

## ProcessingJob

-   job_id

-   version_id

-   status

-   started_at

-   completed_at

-   error_message

## Evidence

-   evidence_id

-   version_id

-   page_number

-   section_title

-   evidence_type

-   source_text

-   normalized_text

-   confidence

## MedicalConcept

-   concept_id

-   evidence_id

-   CUI

-   preferred_term

-   semantic_type

## CSRSection

-   section_id

-   evidence_id

-   ich_section

-   section_title

-   confidence

## EvidenceEmbedding

-   embedding_id

-   evidence_id

-   vector

-   model

-   dimensions

## AuditLog

-   audit_id

-   entity

-   entity_id

-   action

-   timestamp

-   user

# 7. Evidence Canonical Model (ECM)

-   Metadata

-   Pages

-   Sections

-   Paragraphs

-   Tables

-   Figures

-   References

-   Source Locations

-   Confidence Information

# 8. Service Interfaces

## Upload Service

Validate upload, create document/version, trigger processing.

## Parser Service

Convert PDF to ECM using Docling.

## Metadata Service

Extract document and study metadata.

## Evidence Service

Generate evidence nodes.

## UMLS Service

Normalize terminology using UMLS.

## Classification Service

Map evidence to ICH E3.

## Embedding Service

Generate vectors and store in pgvector.

# 9. API Contracts

-   POST /documents/upload

-   GET /documents

-   GET /documents/{id}

-   POST /documents/{id}/process

-   GET /evidence

-   GET /evidence/{id}

-   GET /studies

-   GET /health

# 10. Recommended Folder Structure

backend/app/\
├── api/\
├── core/\
├── db/\
├── models/\
├── repositories/\
├── services/\
├── parsers/\
│ ├── base.py\
│ ├── docling_parser.py\
│ └── azure_parser.py\
├── evidence/\
├── metadata/\
├── umls/\
├── classification/\
├── embeddings/\
├── storage/\
├── workers/\
├── schemas/\
└── utils/

# 11. Implementation Roadmap

  -----------------------------------------------------------------------
  Sprint                              Deliverable
  ----------------------------------- -----------------------------------
  1                                   SQLAlchemy models & Alembic
                                      migrations

  2                                   Upload API & Storage abstraction

  3                                   Docling integration & ECM

  4                                   Metadata extraction

  5                                   Evidence extraction

  6                                   UMLS integration

  7                                   ICH E3 classification

  8                                   Embedding generation

  9                                   Evidence retrieval APIs

  10                                  Integration testing
  -----------------------------------------------------------------------

# 12. Architectural Recommendations

-   Adopt an Evidence-first architecture rather than a document-first
    architecture.

-   Represent the ICH E3 guideline as structured knowledge, not merely
    as a reference PDF.

-   Use provider abstractions for parsers and storage so Azure services
    can replace local implementations later.

-   Introduce a controlled Evidence Type taxonomy from the beginning
    (e.g., Objective, Endpoint, Adverse Event, Laboratory Result, Safety
    Finding).

-   Treat the Evidence Canonical Model as the contract between document
    parsing and downstream processing.
