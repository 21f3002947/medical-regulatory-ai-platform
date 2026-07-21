**Epic 1 -- Functional Requirements Specification (FRS)**

**Medical Regulatory AI Platform\
Version 1.0 -- Evidence Foundation & Document Processing**

# 1. Purpose

Epic 1 establishes the Evidence Foundation of the Medical Regulatory AI
Platform.

The objective is to ingest regulated medical documents, extract
structured evidence, normalize medical terminology, classify evidence
according to the ICH E3 Clinical Study Report (CSR) structure, generate
embeddings, and store traceable evidence for downstream AI-assisted
medical and regulatory writing.

Epic 1 does not generate CSR content. It prepares trusted, auditable,
source-grounded evidence that later epics consume.

# 2. Business Objectives

-   Reduce manual document processing effort.

-   Build a trusted and reusable evidence repository.

-   Preserve traceability from evidence back to source documents.

-   Normalize medical terminology consistently using UMLS.

-   Support regulated medical and regulatory document authoring.

-   Ensure future AI-generated statements can be grounded in approved
    evidence.

# 3. Supported Input Documents (MVP)

-   Clinical Study Reports (CSR)

-   Clinical Protocols

-   Statistical Analysis Plans (SAP)

-   Tables, Listings & Figures (TLFs)

-   Investigator Brochures (IB)

-   Medical Monitoring Reports

-   FDA Drug Labels (future scope)

-   Clinical Study Publications (future scope)

# 4. Stakeholders

  -----------------------------------------------------------------------
  Role                                Responsibility
  ----------------------------------- -----------------------------------
  Medical Writer                      Uses approved evidence for
                                      drafting.

  Regulatory Writer                   Creates and supports submission
                                      documents.

  QC Reviewer                         Reviews evidence traceability and
                                      consistency.

  Clinical Scientist                  Validates clinical and scientific
                                      evidence.

  System Administrator                Manages platform operations and
                                      configuration.

  AI System                           Consumes governed evidence for
                                      downstream generation and
                                      reasoning.
  -----------------------------------------------------------------------

# 5. Functional Requirements

## FR-1 Document Upload

-   Upload supported PDF documents.

-   Validate file type and size.

-   Generate a unique Document ID.

-   Maintain document version history.

## FR-2 Document Storage

-   Store original document, metadata, processing status, version
    information, and upload history.

-   MVP: local storage behind a storage abstraction.

-   Future production: Azure Blob Storage without changing downstream
    business logic.

## FR-3 Document Parsing

-   Use Docling as the MVP parser.

-   Extract pages, sections, headings, paragraphs, tables, lists,
    figure/image metadata, and structured/Markdown representation.

-   Use a provider abstraction so Azure AI Document Intelligence can be
    added later.

## FR-4 Metadata Extraction

-   Extract applicable Study ID, Protocol Number, Sponsor, Document
    Type, Version, Author, Date, Confidentiality, Language, and Total
    Pages.

-   Preserve provenance/confidence where available.

## FR-5 Evidence Extraction

-   Extract structured evidence from narrative paragraphs, tables,
    captions, and lists.

-   Each evidence item shall include Evidence ID, source
    document/version, source location, source text, structured
    representation where applicable, and processing metadata/confidence.

## FR-6 UMLS Terminology Normalization

-   Use licensed UMLS API access to identify and normalize relevant
    medical terminology.

-   Map concepts to UMLS CUIs and retain preferred terms/synonyms where
    appropriate.

-   Never overwrite original source terminology; UMLS is an enrichment
    layer.

## FR-7 ICH E3 / CSR Classification

-   Represent the ICH E3 CSR guideline as structured template/knowledge
    configuration rather than only as an uploaded PDF.

-   Map evidence to one or more applicable CSR sections.

-   Preserve the guideline/template version used for classification.

## FR-8 Embedding Generation

-   Generate embeddings for eligible evidence.

-   Store vector and model/provider/version metadata for reproducibility
    and future re-embedding.

## FR-9 Evidence Repository

-   Persist evidence, metadata, provenance, UMLS concept links, CSR
    mappings, embeddings, version information, and processing history.

## FR-10 Retrieval Foundation

-   Persist data needed for keyword, semantic/vector, hybrid,
    metadata-filtered, CSR-section-filtered, and terminology-aware
    retrieval.

-   Full governed retrieval/orchestration may be delivered in the
    appropriate downstream epic.

## FR-11 Auditability and Provenance

-   Every evidence item shall be traceable to its source
    document/version and source location where available.

-   Record extraction/processing version and processing timestamp
    sufficient for human verification.

# 6. Non-Functional Requirements

  -----------------------------------------------------------------------
  Category                            Requirement
  ----------------------------------- -----------------------------------
  Traceability                        Evidence must be traceable to
                                      approved source content and
                                      version.

  Security                            Secrets must not be hard-coded;
                                      secure secret management must be
                                      supported.

  Extensibility                       Parser and storage providers must
                                      support local MVP and future Azure
                                      implementations.

  Scalability                         Support asynchronous/background
                                      processing for large documents and
                                      future scale-out.

  Reliability                         Processing status, failures,
                                      retries, and partial processing
                                      must be observable and recoverable.

  Maintainability                     Use clear service boundaries, typed
                                      contracts, migrations, logging, and
                                      automated tests.

  Reproducibility                     Record relevant parser,
                                      terminology, classification, and
                                      embedding model/version metadata.
  -----------------------------------------------------------------------

# 7. Technology / Integration Direction

  -----------------------------------------------------------------------
  Capability              MVP / Current           Future / Production
  ----------------------- ----------------------- -----------------------
  Document Parsing        Docling                 Azure AI Document
                                                  Intelligence via
                                                  adapter

  Document Storage        Local storage           Azure Blob Storage
                          abstraction             

  Medical Terminology     UMLS API                UMLS API / governed
                                                  terminology services

  Database                PostgreSQL              PostgreSQL

  Vector Storage          pgvector                pgvector / approved
                                                  enterprise vector
                                                  capability
  -----------------------------------------------------------------------

# 8. Out of Scope for Epic 1

-   Full CSR drafting/generation workflows

-   End-to-end AI writing copilot behavior

-   Reviewer approval workflows beyond evidence/audit foundations

-   Automated regulatory QC workflows

-   Multi-agent/LangGraph drafting orchestration

# 9. Acceptance Criteria

1.  A supported regulatory document can be ingested and assigned a
    persistent identity/version.

2.  The original document is preserved through the configured storage
    abstraction.

3.  Docling parses the document into a normalized internal
    representation with source locations where available.

4.  Relevant metadata and structured evidence are extracted and
    persisted.

5.  Medical terminology is enriched/normalized using UMLS while
    preserving original text.

6.  Evidence is mapped to the structured ICH E3 CSR template/sections.

7.  Eligible evidence is embedded and persisted in PostgreSQL/pgvector
    with model metadata.

8.  Every persisted evidence item maintains verifiable provenance to its
    source.

9.  Processing status and failures are observable and auditable.

10. The architecture permits future Docling-to-Azure substitution
    without redesigning downstream evidence logic.

# 10. Definition of Done

-   Approved Epic 1 functional scope is implemented.

-   Database migrations and domain models are version-controlled.

-   Unit and integration tests for core ingestion/evidence flows pass.

-   At least one representative regulatory document completes the
    end-to-end Epic 1 pipeline.

-   Evidence provenance can be verified against the source document.

-   UMLS and ICH E3 integrations are incorporated into the evidence
    model.

-   Provider abstractions for document parsing and storage are
    documented and tested.

-   Implementation and operational documentation are updated.

# 11. Key Architectural Principles

-   Evidence-first: downstream AI consumes governed evidence rather than
    relying directly on raw-document prompting.

-   Source preservation: original source content remains authoritative
    and immutable by enrichment processes.

-   Canonical normalization: parser-specific output is converted into an
    internal normalized document/evidence model.

-   Provider abstraction: Docling/local services can later be
    supplemented or replaced by Azure implementations without rewriting
    downstream domain logic.

-   Regulatory structure as knowledge: ICH E3 is represented as
    structured template/configuration for classification and downstream
    authoring.

-   Terminology enrichment: UMLS adds standardized medical semantics
    while preserving original terminology and provenance.
