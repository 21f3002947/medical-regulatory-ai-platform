# Medical Regulatory AI Platform

# 06 – Data Flow Architecture

**Document ID:** SA-006

**Version:** 1.0

**Status:** Draft

**Owner:** Lily Sinha

---

# 1. Purpose

This document describes how data flows through the Medical Regulatory AI Platform from the moment a source document is uploaded until a final approved regulatory document is published.

The platform follows an **Evidence-First Architecture**, where every AI-generated statement must originate from validated evidence.

This document defines:

- Document lifecycle
- Evidence lifecycle
- Metadata lifecycle
- AI workflow
- Review workflow
- Governance workflow
- Integration workflow

---

# 2. Core Data Flow Philosophy

The platform follows the principle:

```

Document

↓

Evidence

↓

Knowledge

↓

Retrieval

↓

AI Generation

↓

Validation

↓

Human Review

↓

Governance

↓

Enterprise Publication

```

No AI generation occurs before evidence retrieval.

---

# 3. High-Level End-to-End Flow

```

Medical Writer

↓

Upload Clinical Documents

↓

Evidence Platform

↓

Governed Retrieval Platform

↓

AI Authoring Platform

↓

Quality Assurance Platform

↓

Reviewer Workflow Platform

↓

AI Governance Platform

↓

Enterprise Integration Platform

↓

Approved Enterprise Document

```

---

# 4. Document Ingestion Flow (Epic 1)

## Step 1 – Upload

Input:

- Clinical Protocol
- SAP
- CSR
- TLF
- Investigator Brochure
- CRF
- Safety Reports

User uploads document.

↓

Stored in

Azure Blob Storage

↓

Event Published

DocumentUploaded

---

## Step 2 – Document Intelligence

Azure AI Document Intelligence performs

- OCR
- Layout Detection
- Table Extraction
- Heading Detection
- Key-Value Extraction

↓

Output

Structured Document Model

↓

Event

OCRCompleted

---

## Step 3 – Metadata Extraction

Evidence Platform extracts

- Study ID
- Protocol ID
- Sponsor
- Country
- Phase
- Therapeutic Area
- Version
- Effective Date
- Author

↓

Stored in PostgreSQL

↓

Event

MetadataExtracted

---

## Step 4 – Section Detection

Examples

- Objectives
- Endpoints
- Inclusion Criteria
- Exclusion Criteria
- Statistical Methods
- Results
- Conclusions

↓

Each section becomes independently searchable.

---

## Step 5 – Chunk Generation

Large documents are divided into semantic chunks.

Example

Protocol

↓

Objectives

↓

Eligibility

↓

Safety

↓

Statistics

↓

Endpoints

Each chunk receives

- Chunk ID
- Section ID
- Document ID
- Page Number
- Parent Section
- Version

---

# 5. Medical Terminology Enrichment

Every chunk is enriched using controlled vocabularies.

Supported terminologies

- ICD-10
- MedDRA
- SNOMED CT
- RxNorm
- UMLS

Example

"Headache"

↓

MedDRA

↓

Preferred Term

↓

Concept ID

↓

Stored as metadata

---

# 6. Embedding Generation

Each chunk is converted into an embedding.

↓

Embedding stored in

pgvector

Metadata stored in PostgreSQL

Relationships stored in Neo4j

Event

EmbeddingsGenerated

---

# 7. Evidence Repository

Evidence consists of:

- Original text
- Chunk
- Metadata
- Medical concepts
- Citation
- Source document
- Confidence
- Version
- Embedding

Evidence becomes the single source of truth.

---

# 8. Governed Retrieval Flow (Epic 2)

Medical Writer requests

"Generate CSR Efficacy Section"

↓

LangGraph starts workflow

↓

Retrieval Service receives request

↓

Hybrid Retrieval

Uses

- Semantic Search (pgvector)
- Metadata Search (PostgreSQL)
- Knowledge Graph (Neo4j)
- Keyword Search
- Template Search

↓

Results merged

↓

Reranking

↓

Top evidence selected

↓

Evidence Package created

↓

EvidenceReturned

---

# 9. Prompt Construction (Epic 3)

Prompt Builder receives

Evidence Package

↓

Adds

- User request
- Template
- Writing instructions
- Regulatory guidance
- Prompt version
- Citation placeholders

↓

Prompt sent to

Azure OpenAI

Claude

Gemini

---

# 10. AI Generation

LLM returns

Generated Draft

↓

Every paragraph linked to

Evidence IDs

↓

Every sentence linked to

Citation

↓

Draft stored

↓

Event

DraftGenerated

---

# 11. Deterministic Validation (Epic 4)

Quality Service validates

Numerical Consistency

↓

Citation Validation

↓

Table Validation

↓

Medical Terminology

↓

Cross-document Consistency

↓

Template Compliance

↓

QC Report generated

↓

If failed

↓

Back to Authoring

↓

If passed

↓

QCCompleted

---

# 12. Safety Narrative Flow (Epic 5)

If workflow requires patient narratives

↓

Safety Platform activated

↓

Retrieve

Patient data

↓

Timeline reconstruction

↓

Adverse Event chronology

↓

Narrative generation

↓

Medical validation

↓

NarrativeCompleted

---

# 13. Human Review (Epic 6)

Reviewer receives

Draft

↓

Review comments

↓

Edit

↓

Approve

or

Reject

↓

Version stored

↓

ReviewApproved

---

# 14. AI Governance (Epic 7)

Governance Platform evaluates

Groundedness

↓

Faithfulness

↓

Hallucination Detection

↓

Prompt Version

↓

Model Version

↓

Reviewer Feedback

↓

Audit Log

↓

GovernanceCompleted

---

# 15. Enterprise Publication (Epic 8)

Approved document

↓

Submission Packaging

↓

Export

↓

Enterprise Systems

Examples

- Veeva
- SharePoint
- eTMF
- Regulatory Submission Repository

↓

SubmissionPublished

---

# 16. Azure Service Bus Events

Major business events

- DocumentUploaded
- OCRCompleted
- MetadataExtracted
- ChunkCreated
- EmbeddingsGenerated
- EvidenceRetrieved
- DraftGenerated
- QCCompleted
- ReviewApproved
- GovernanceCompleted
- SubmissionPublished

Events allow services to remain loosely coupled.

---

# 17. Data Stores

| Data | Storage |
|-------|---------|
| Source Documents | Azure Blob Storage |
| Metadata | PostgreSQL |
| Embeddings | pgvector |
| Knowledge Graph | Neo4j |
| Cache | Redis |
| Audit Logs | PostgreSQL + Azure Monitor |
| Generated Documents | Blob Storage |
| Review History | PostgreSQL |

---

# 18. LangGraph Workflow

LangGraph orchestrates

```

Upload

↓

Evidence

↓

Retrieval

↓

Authoring

↓

Quality

↓

Reviewer

↓

Governance

↓

Integration

```

LangGraph does not own business logic.

Each node invokes the appropriate business service.

---

# 19. Error Handling Flow

```

Failure

↓

Retry

↓

If Retry Fails

↓

Dead Letter Queue

↓

Operations Notification

↓

Manual Investigation

```

Every error is logged using Application Insights.

---

# 20. Security During Data Flow

Every stage enforces

- Microsoft Entra ID authentication
- RBAC authorization
- TLS encryption
- Key Vault secrets
- Audit logging
- Immutable evidence provenance

No data bypasses security validation.

---

# 21. Performance Considerations

The platform optimizes

- Parallel document processing
- Asynchronous OCR
- Cached retrieval
- Independent service scaling
- Vector index optimization
- Redis caching
- Streaming AI responses

---

# 22. End-to-End Example

A medical writer uploads:

Protocol.pdf

↓

Azure Blob Storage

↓

Azure AI Document Intelligence

↓

Evidence Extraction

↓

Chunk Generation

↓

ICD / MedDRA enrichment

↓

Embedding Generation

↓

Evidence Repository

↓

Medical Writer requests

"Generate CSR Efficacy"

↓

Retrieval Platform

↓

LangGraph

↓

Prompt Builder

↓

Claude

↓

Draft Generated

↓

Quality Validation

↓

Reviewer Approval

↓

Governance Audit

↓

Published to Veeva

---

# 23. Summary

The Data Flow Architecture establishes a controlled, evidence-driven lifecycle for all information processed by the Medical Regulatory AI Platform.

Documents are transformed into structured evidence, enriched with medical terminology, indexed for semantic retrieval, orchestrated through LangGraph, validated deterministically, reviewed by humans, governed for AI quality, and finally published to enterprise systems.

This architecture ensures traceability, explainability, regulatory compliance, and scalability while supporting trustworthy AI-assisted medical and regulatory writing.