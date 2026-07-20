# Medical Regulatory AI Platform

# 05 – Microservices Architecture

**Document ID:** SA-005

**Version:** 1.0

**Status:** Draft

**Owner:** Lily Sinha

---

# 1. Purpose

This document defines the microservice architecture of the Medical Regulatory AI Platform.

Each microservice represents a single business capability and belongs to exactly one business domain (Epic). Services communicate through well-defined REST APIs and asynchronous events, and each service owns its own data.

This document serves as the blueprint for the `services/` directory in the implementation repository.

---

# 2. Microservice Design Principles

Every microservice must:

- Follow Domain-Driven Design (DDD).
- Follow Clean Architecture.
- Expose REST APIs.
- Publish and consume domain events.
- Own its database schema.
- Be independently deployable.
- Be independently scalable.
- Be independently testable.
- Emit logs, metrics, and traces.
- Never access another service's database directly.

---

# 3. Repository Mapping

```

services/

├── evidence-service
├── retrieval-service
├── authoring-service
├── quality-service
├── safety-service
├── reviewer-service
├── governance-service
├── integration-service

```

Each service follows the same internal structure.

```

service-name/

app/
domain/
application/
infrastructure/
api/
tests/
Dockerfile
requirements.txt

```

---

# 4. Epic 1 – Evidence Platform

## Service: evidence-service

### Purpose

Ingest and transform source documents into structured evidence.

### Responsibilities

- Document upload
- OCR orchestration
- Metadata extraction
- Section detection
- Chunk generation
- Citation creation
- Provenance tracking
- Evidence indexing

### Primary APIs

POST /documents/upload

GET /documents/{id}

GET /evidence/{id}

GET /citations/{id}

### Events Published

- DocumentUploaded
- OCRCompleted
- EvidenceExtracted
- MetadataCreated

### Events Consumed

- DocumentSubmitted

### Database

PostgreSQL

### Storage

Azure Blob Storage

### Azure Services

- Blob Storage
- Azure AI Document Intelligence

### LangGraph Role

Provides structured evidence to downstream workflows.

---

# 5. Epic 2 – Governed Retrieval Platform

## Service: retrieval-service

### Purpose

Retrieve trusted evidence for AI generation.

### Responsibilities

- Semantic search
- Hybrid search
- Metadata search
- Citation lookup
- Reranking
- Evidence packaging
- Template retrieval

### APIs

POST /retrieve

POST /search

GET /templates

### Events Published

EvidenceRetrieved

### Events Consumed

EvidenceExtracted

### Database

PostgreSQL

pgvector

Neo4j

Redis

### Azure Services

Azure Database for PostgreSQL

### LangGraph Role

Supplies evidence packages for prompts.

---

# 6. Epic 3 – AI Authoring Platform

## Service: authoring-service

### Purpose

Generate evidence-grounded medical documents.

### Responsibilities

- Prompt construction
- Prompt templates
- Section drafting
- CSR generation
- Protocol drafting
- Citation insertion
- Draft assembly

### APIs

POST /draft

POST /generate-section

GET /draft/{id}

### Events Published

DraftGenerated

### Events Consumed

EvidenceRetrieved

### Databases

PostgreSQL

### External Systems

Azure OpenAI

Claude

Gemini

### LangGraph Role

Primary orchestration target.

---

# 7. Epic 4 – Quality Assurance Platform

## Service: quality-service

### Purpose

Validate generated content.

### Responsibilities

- Citation validation
- Numeric validation
- Table validation
- Medical terminology validation
- Cross-document consistency
- Compliance checks

### APIs

POST /validate

GET /validation-report/{id}

### Events Published

QCCompleted

ValidationFailed

### Events Consumed

DraftGenerated

### Database

PostgreSQL

### LangGraph Role

Determines whether drafts proceed to review.

---

# 8. Epic 5 – Safety Narrative Platform

## Service: safety-service

### Purpose

Generate patient and safety narratives.

### Responsibilities

- Timeline reconstruction
- Adverse event analysis
- Narrative generation
- Narrative validation

### APIs

POST /generate-narrative

GET /narrative/{id}

### Events Published

NarrativeGenerated

### Events Consumed

EvidenceRetrieved

### Database

PostgreSQL

Neo4j

### LangGraph Role

Invoked only for safety-related workflows.

---

# 9. Epic 6 – Reviewer Workflow Platform

## Service: reviewer-service

### Purpose

Manage human review and approvals.

### Responsibilities

- Assign reviewers
- Capture comments
- Track changes
- Version control
- Approval workflow
- Reviewer dashboards

### APIs

POST /review

POST /approve

POST /reject

GET /review-history/{id}

### Events Published

ReviewApproved

ReviewRejected

### Events Consumed

QCCompleted

### Database

PostgreSQL

### LangGraph Role

Introduces Human-in-the-Loop checkpoints.

---

# 10. Epic 7 – AI Governance Platform

## Service: governance-service

### Purpose

Monitor and govern AI usage.

### Responsibilities

- Groundedness evaluation
- Hallucination detection
- Prompt version tracking
- Model version tracking
- Audit logging
- AI evaluation metrics

### APIs

POST /evaluate

GET /audit/{id}

GET /metrics

### Events Published

GovernanceCompleted

### Events Consumed

DraftGenerated

ReviewApproved

### Database

PostgreSQL

### Azure Services

Azure Monitor

Application Insights

### LangGraph Role

Evaluates workflow quality.

---

# 11. Epic 8 – Enterprise Integration Platform

## Service: integration-service

### Purpose

Publish documents to enterprise systems.

### Responsibilities

- Veeva integration
- SharePoint integration
- eTMF integration
- Submission packaging
- Notifications
- External API adapters

### APIs

POST /publish

POST /export

GET /status

### Events Published

SubmissionPublished

### Events Consumed

ReviewApproved

### Database

PostgreSQL

### Azure Services

Azure Service Bus

### LangGraph Role

Final workflow stage.

---

# 12. Supporting Shared Services

The following are not business microservices but shared platform capabilities.

## Authentication Service

- Microsoft Entra ID integration
- JWT validation
- RBAC

---

## Notification Service

- Email
- Teams notifications
- Workflow alerts

---

## Audit Service

- Immutable audit logs
- User activity
- Regulatory traceability

---

## Configuration Service

- Environment configuration
- Prompt versions
- Feature flags

---

## File Service

- Secure document download
- Blob access abstraction

---

# 13. Inter-Service Communication

## Synchronous

REST APIs

Examples:

- Upload document
- Retrieve evidence
- Generate draft
- Validate draft

## Asynchronous

Azure Service Bus

Events:

- DocumentUploaded
- EvidenceExtracted
- DraftGenerated
- QCCompleted
- ReviewApproved
- SubmissionPublished

---

# 14. Service Dependency Rules

Allowed:

```

API Gateway

↓

LangGraph

↓

Business Services

↓

Infrastructure

```

Not Allowed:

- Service A accessing Service B's database.
- Controllers calling Azure SDKs directly.
- UI calling databases.
- LangGraph implementing business rules.

---

# 15. Scaling Strategy

Each service scales independently.

| Service | Scale Trigger |
|----------|---------------|
| evidence-service | Large document ingestion |
| retrieval-service | High search traffic |
| authoring-service | Increased AI generation requests |
| quality-service | Validation workload |
| safety-service | Narrative generation volume |
| reviewer-service | Concurrent reviewers |
| governance-service | AI evaluation load |
| integration-service | Publishing and export requests |

AKS Horizontal Pod Autoscaler (HPA) manages service scaling.

---

# 16. Security Responsibilities

Every service must:

- Validate JWT tokens.
- Enforce RBAC.
- Log audit events.
- Encrypt sensitive data.
- Retrieve secrets from Azure Key Vault.
- Never expose internal endpoints publicly.

---

# 17. Observability

Every service emits:

- Structured logs
- Metrics
- Distributed traces
- Health checks
- Business events

These are collected through:

- Azure Monitor
- Application Insights
- OpenTelemetry

---

# 18. Service Lifecycle

Each service follows the same lifecycle:

```

Request

↓

Validation

↓

Business Logic

↓

Persistence

↓

Event Publication

↓

Response

```

---

# 19. Future Services

The architecture supports additional services such as:

- Knowledge Graph Service
- Medical Terminology Service
- Prompt Management Service
- Evaluation Service
- Template Management Service
- Analytics Service
- User Profile Service
- Reporting Service

These can be added without affecting existing bounded contexts.

---

# 20. Summary

The Medical Regulatory AI Platform is implemented as a collection of independently deployable, domain-aligned microservices.

Each service owns a specific business capability, communicates through APIs and events, follows Clean Architecture and Domain-Driven Design, and integrates with Azure-native services to deliver a scalable, secure, and maintainable enterprise platform.

This microservice catalog serves as the authoritative reference for creating the `services/` directory and implementing each service consistently.