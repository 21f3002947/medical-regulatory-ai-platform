# Medical Regulatory AI Platform

# 02 – Architecture Principles

**Document ID:** SA-002

**Version:** 1.0

**Status:** Draft

**Owner:** Lily Sinha

---

# 1. Purpose

This document defines the architectural principles that govern the design, implementation, deployment, and evolution of the Medical Regulatory AI Platform.

These principles ensure consistency across all eight business platforms (Epics) and establish the engineering standards that every component must follow.

Every service, API, database schema, LangGraph workflow, Azure resource, and user interface shall comply with these principles.

---

# 2. Guiding Philosophy

The platform is designed around one fundamental philosophy:

> **Evidence Before AI**

Artificial Intelligence is used to synthesize approved evidence—not invent clinical knowledge.

Every generated sentence must be:

- Evidence-backed
- Traceable
- Explainable
- Reviewable
- Auditable

---

# 3. Principle 1 – Domain Driven Design (DDD)

## Objective

Organize software around business capabilities instead of technical layers.

The business domains for this platform are the eight Epics.

| Domain | Responsibility |
|----------|----------------|
| Evidence Platform | Evidence ingestion and management |
| Governed Retrieval | Evidence discovery |
| AI Authoring | Document generation |
| Quality Platform | Deterministic validation |
| Safety Narrative | Patient narratives |
| Reviewer Workflow | Human collaboration |
| AI Governance | Monitoring and compliance |
| Enterprise Integration | External systems |

Each Epic represents a **Bounded Context**.

No business logic should span multiple bounded contexts.

---

# 4. Principle 2 – Clean Architecture

Business logic must remain independent of technology.

Dependencies always point inward.

```
Presentation

↓

Application

↓

Domain

↓

Infrastructure
```

Business rules must never depend upon:

- Azure SDKs
- FastAPI
- PostgreSQL
- LangGraph
- Redis
- Blob Storage

Technology can change.

Business rules should not.

---

# 5. Principle 3 – Hexagonal Architecture

External systems are accessed only through adapters.

Examples:

```
Evidence Service

↓

Storage Port

↓

Azure Blob Adapter
```

```
Authoring Service

↓

LLM Port

↓

Claude Adapter

↓

Azure OpenAI Adapter

↓

Gemini Adapter
```

Benefits

- Easy testing
- Easy provider replacement
- Loose coupling

---

# 6. Principle 4 – SOLID Principles

Every service should follow SOLID.

Examples

Evidence Upload Service

Single Responsibility

Handles upload only.

Metadata Extraction Service

Handles metadata only.

Citation Service

Handles citations only.

Avoid "God Services."

---

# 7. Principle 5 – API First Design

Every platform exposes APIs.

Internal communication

REST

External integrations

REST

Asynchronous communication

Azure Service Bus

APIs are defined before implementation.

---

# 8. Principle 6 – Microservice Architecture

Every Epic is independently deployable.

Each service owns:

- APIs
- Database
- Business Rules
- Tests

Services communicate through:

REST

or

Events

Never through shared database tables.

---

# 9. Principle 7 – Event Driven Architecture

The platform publishes business events.

Examples

DocumentUploaded

EvidenceExtracted

MetadataCompleted

DraftGenerated

QCCompleted

ReviewApproved

SubmissionPublished

Azure Service Bus transports these events.

Benefits

- Loose coupling
- Scalability
- Fault isolation

---

# 10. Principle 8 – Evidence Before Generation

This is the most important principle.

The platform never asks an LLM to generate text without retrieving evidence.

Workflow

```
Documents

↓

Evidence Extraction

↓

Governed Retrieval

↓

Prompt Assembly

↓

LLM

↓

Generated Draft
```

Generation without evidence is prohibited.

---

# 11. Principle 9 – Retrieval Before Reasoning

The LLM reasons only on retrieved context.

It never scans the entire document repository.

Retrieval may include

- Semantic Search
- Metadata Search
- Hybrid Search
- Citation Search
- Template Search

---

# 12. Principle 10 – Human-in-the-Loop

AI assists.

Humans approve.

Mandatory review stages exist for:

CSR

Protocol

Clinical Summary

Narrative

Safety Documents

AI can recommend.

Only reviewers approve.

---

# 13. Principle 11 – Deterministic Validation

Whenever possible

Algorithms

>

LLMs

Examples

✓ Numerical Validation

✓ Table Validation

✓ Citation Validation

✓ Template Validation

✓ Reference Validation

LLMs are reserved for semantic reasoning.

---

# 14. Principle 12 – Explainable AI

Every generated sentence must include:

Evidence ID

Source Document

Section

Page Number

Confidence Score

Generated Time

LLM Version

Prompt Version

This supports complete auditability.

---

# 15. Principle 13 – Enterprise Security

Security is built into every layer.

Authentication

Microsoft Entra ID

Authorization

Role Based Access Control

Secrets

Azure Key Vault

Encryption

TLS

AES

Auditing

Immutable logs

Least privilege applies everywhere.

---

# 16. Principle 14 – Cloud Native Design

Platform characteristics

Containerized

Stateless APIs

Elastic Scaling

Managed Storage

Infrastructure as Code

Observability

Self Healing

Deployment

AKS

---

# 17. Principle 15 – Configuration over Hard Coding

Never hardcode

Azure URLs

Database credentials

LLM endpoints

API Keys

Prompt Versions

Templates

Everything belongs in configuration.

---

# 18. Principle 16 – Observability First

Every service produces

Logs

Metrics

Traces

Health Checks

Audit Events

Telemetry

Azure Monitor

Application Insights

OpenTelemetry

---

# 19. Principle 17 – AI Governance

Every AI response must be evaluated.

Evaluation includes

Groundedness

Faithfulness

Citation Completeness

Prompt Version

Hallucination Detection

Reviewer Feedback

Regression Results

---

# 20. Principle 18 – Version Everything

Version

Prompts

Templates

Evidence

Models

Embeddings

Documents

Policies

APIs

Nothing should be overwritten.

---

# 21. Principle 19 – Modular Repository

Repository organization follows architecture.

```
Architecture

↓

Repository

↓

Services

↓

Implementation
```

Folders are created because the architecture requires them—not because a framework suggests them.

---

# 22. Principle 20 – Continuous Evolution

The architecture is expected to evolve.

Every major architectural change must be documented using an Architecture Decision Record (ADR).

No undocumented architectural changes are allowed.

---

# 23. Principles Applied to the Eight Epics

| Epic | Primary Principles |
|------|--------------------|
| Evidence Platform | Evidence First, DDD, Clean Architecture |
| Governed Retrieval | Retrieval Before Reasoning, API First |
| AI Authoring | Explainable AI, Human-in-the-Loop |
| Quality Platform | Deterministic Validation |
| Safety Narrative | Domain Isolation |
| Reviewer Workflow | Version Everything |
| AI Governance | AI Governance, Observability |
| Enterprise Integration | Hexagonal Architecture, Event Driven |

---

# 24. Principles Applied to Technology Stack

FastAPI

- Clean Architecture
- Async APIs

LangGraph

- Workflow orchestration
- State management

PostgreSQL

- Transactional data

pgvector

- Semantic retrieval

Neo4j

- Knowledge relationships

Azure Blob

- Document repository

Azure AI Document Intelligence

- OCR and document parsing

Azure Service Bus

- Event driven communication

Azure Monitor

- Observability

Microsoft Entra ID

- Identity management

---

# 25. Architecture Compliance Checklist

Before implementing any service verify:

□ Is it inside the correct bounded context?

□ Does it follow Clean Architecture?

□ Does it expose APIs only?

□ Does it avoid shared databases?

□ Does it retrieve evidence before generation?

□ Is business logic framework independent?

□ Is every external dependency behind an adapter?

□ Is it observable?

□ Is it secure?

□ Is it versioned?

If any answer is "No", the design must be reviewed before implementation.

---

# 26. Summary

The Medical Regulatory AI Platform is built upon evidence-first engineering principles.

Architecture decisions prioritize trust, explainability, modularity, and regulatory compliance over implementation convenience.

Every component—from AI workflows to Azure infrastructure—must adhere to these principles to ensure the platform remains scalable, maintainable, and enterprise-ready.