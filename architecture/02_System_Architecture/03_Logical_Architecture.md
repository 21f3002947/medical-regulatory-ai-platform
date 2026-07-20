# Medical Regulatory AI Platform

# 03 – Logical Architecture

**Document ID:** SA-003

**Version:** 1.0

**Status:** Draft

**Owner:** Lily Sinha

---

# 1. Purpose

This document defines the logical architecture of the Medical Regulatory AI Platform.

It explains how the platform is logically decomposed into business capabilities, application layers, services, and workflows, independent of physical deployment or infrastructure.

The logical architecture serves as the bridge between business requirements and technical implementation.

It answers the following questions:

- What logical components exist?
- How do they collaborate?
- What responsibilities does each component own?
- How does a document flow through the platform?
- How do the eight Epics interact?
- Where does LangGraph fit?
- How should the repository be organized?

---

# 2. Architecture Philosophy

The platform is designed around one guiding workflow:

```

Clinical Documents

↓

Evidence

↓

Retrieval

↓

AI Authoring

↓

Validation

↓

Human Review

↓

Governance

↓

Enterprise Systems

```

No component is allowed to bypass this workflow.

Every generated document must pass through each logical stage before becoming an approved regulatory artifact.

---

# 3. Logical Architecture Layers

The platform is divided into six logical layers.

```

+----------------------------------------------------+
|                Presentation Layer                  |
+----------------------------------------------------+

↓

+----------------------------------------------------+
|                 API Gateway Layer                  |
+----------------------------------------------------+

↓

+----------------------------------------------------+
|          AI Orchestration (LangGraph)              |
+----------------------------------------------------+

↓

+----------------------------------------------------+
|          Business Capability Services              |
+----------------------------------------------------+

↓

+----------------------------------------------------+
|            Data & Knowledge Layer                  |
+----------------------------------------------------+

↓

+----------------------------------------------------+
|           Infrastructure Services                  |
+----------------------------------------------------+

```

Each layer has a clearly defined responsibility.

---

# 4. Layer Responsibilities

## 4.1 Presentation Layer

Provides user interfaces.

Components

- React Web Portal
- Medical Writer Dashboard
- Reviewer Dashboard
- Admin Console
- AI Chat Interface
- Analytics Dashboard

Responsibilities

- User interaction
- Visualization
- Document editing
- Review workflow
- Authentication
- Notifications

---

## 4.2 API Layer

Implemented using FastAPI.

Responsibilities

- Authentication
- Authorization
- REST APIs
- Request validation
- Response formatting
- Rate limiting

Controllers never contain business logic.

---

## 4.3 AI Orchestration Layer

Implemented using LangGraph.

Responsibilities

- Workflow orchestration
- Agent coordination
- State management
- Tool invocation
- Human approval checkpoints
- Retry logic
- Error recovery

LangGraph never owns business rules.

It orchestrates business services.

---

## 4.4 Business Services Layer

Contains all business capabilities.

This layer contains the eight Epics.

Every Epic owns:

- Domain logic
- APIs
- Validation
- Domain models
- Events

No Epic accesses another Epic's database directly.

---

## 4.5 Data Layer

Responsible for persistent storage.

Includes

PostgreSQL

pgvector

Neo4j

Redis

Azure Blob Storage

Every data store has a clearly defined purpose.

---

## 4.6 Infrastructure Layer

Provides supporting capabilities.

Azure Services

- Azure Blob Storage
- Azure AI Document Intelligence
- Azure Service Bus
- Azure Monitor
- Application Insights
- Azure Key Vault
- Microsoft Entra ID
- AKS

Infrastructure never contains business logic.

---

# 5. Business Capability Map

The platform consists of eight business domains.

```

Evidence Platform

↓

Governed Retrieval

↓

AI Authoring

↓

Quality Assurance

↓

Safety Narratives

↓

Reviewer Workflow

↓

AI Governance

↓

Enterprise Integration

```

Each platform exposes APIs and publishes events.

---

# 6. Epic Responsibilities

## Epic 1 – Evidence Platform

Purpose

Convert raw clinical documents into structured evidence.

Major Services

- Document Upload
- OCR
- Metadata Extraction
- Section Detection
- Medical Terminology Mapping
- Evidence Repository
- Citation Service

Output

Evidence Objects

---

## Epic 2 – Governed Retrieval

Purpose

Retrieve trusted evidence.

Major Services

- Semantic Search
- Hybrid Search
- Metadata Search
- Citation Retrieval
- Reranking
- Template Retrieval

Output

Evidence Package

---

## Epic 3 – AI Authoring

Purpose

Generate evidence-grounded drafts.

Major Services

- Prompt Builder
- Prompt Library
- Section Generator
- CSR Generator
- Protocol Generator
- Citation Inserter

Output

Draft Document

---

## Epic 4 – Quality Assurance

Purpose

Verify generated content.

Major Services

- Citation Validator
- Numerical Validator
- Cross-document Validator
- Table Validator
- Medical Terminology Validator

Output

QC Report

---

## Epic 5 – Safety Narrative

Purpose

Generate safety narratives.

Major Services

- Timeline Builder
- AE Parser
- Narrative Generator
- Narrative Validator

Output

Safety Narrative

---

## Epic 6 – Reviewer Workflow

Purpose

Manage collaborative review.

Major Services

- Assignment Service
- Comments
- Version History
- Approvals
- Reviewer Dashboard

Output

Approved Document

---

## Epic 7 – AI Governance

Purpose

Ensure trustworthy AI.

Major Services

- Prompt Evaluation
- Groundedness
- Hallucination Detection
- Regression Testing
- Audit Logs

Output

Governance Reports

---

## Epic 8 – Enterprise Integration

Purpose

Integrate with enterprise systems.

Major Services

- Veeva Adapter
- SharePoint Adapter
- eTMF Adapter
- Submission Packaging
- Notification Service

Output

Published Document

---

# 7. LangGraph Position

LangGraph sits between the API layer and business services.

```

FastAPI

↓

LangGraph

↓

Evidence Platform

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

Enterprise Integration

```

LangGraph performs orchestration only.

Business rules remain inside each service.

---

# 8. End-to-End Logical Workflow

Step 1

User uploads Protocol.

↓

Evidence Platform extracts structured evidence.

↓

Evidence stored.

↓

Retrieval Platform indexes evidence.

↓

Medical Writer requests CSR draft.

↓

LangGraph orchestrates workflow.

↓

Evidence retrieved.

↓

Prompt generated.

↓

LLM generates section.

↓

Quality validation executed.

↓

Reviewer reviews.

↓

Governance records audit.

↓

Enterprise Integration publishes document.

---

# 9. Communication Patterns

Synchronous

REST APIs

Used for

- Login
- Upload
- Search
- Draft Generation

Asynchronous

Azure Service Bus

Used for

- OCR Completed
- Evidence Extracted
- Draft Ready
- QC Completed
- Review Approved
- Submission Published

---

# 10. Data Ownership

Every Epic owns its own data.

Example

Evidence Platform

↓

Evidence Database

Reviewer Platform

↓

Reviewer Database

AI Governance

↓

Governance Database

Shared databases are prohibited.

---

# 11. Error Handling Strategy

Every service follows a common strategy.

Validation Error

↓

Business Error

↓

Retryable Error

↓

Infrastructure Error

↓

Dead Letter Queue (if asynchronous)

Every error is logged and traced.

---

# 12. Repository Mapping

Logical architecture maps directly to repository structure.

```

frontend/

↓

services/

evidence-service/

retrieval-service/

authoring-service/

quality-service/

safety-service/

review-service/

governance-service/

integration-service/

↓

shared/

↓

sdk/

↓

deployment/

```

This mapping ensures architecture and implementation remain aligned.

---

# 13. Design Constraints

The following constraints apply:

- No business logic in controllers.
- No direct database sharing.
- No AI generation without retrieval.
- No direct calls to LLMs outside the Authoring Platform.
- All external systems accessed through adapters.
- All inter-service communication via APIs or events.
- Every generated sentence must retain evidence provenance.

---

# 14. Summary

The logical architecture establishes a modular, layered, and domain-driven structure for the Medical Regulatory AI Platform.

Each Epic is an independent business capability coordinated by LangGraph, supported by FastAPI APIs, backed by dedicated data stores, and deployed on Azure.

This architecture ensures scalability, maintainability, regulatory compliance, and traceability while allowing each capability to evolve independently without impacting the rest of the platform.