# Medical Regulatory AI Platform

# 04 – Physical Architecture

**Document ID:** SA-004

**Version:** 1.0

**Status:** Draft

**Owner:** Lily Sinha

---

# 1. Purpose

This document describes the physical deployment architecture of the Medical Regulatory AI Platform.

While the Logical Architecture defines *what* components exist and how they collaborate, the Physical Architecture defines *where* these components are deployed and how Azure services support them.

This document covers:

- Azure deployment topology
- Infrastructure layout
- Networking
- Compute
- Storage
- Messaging
- AI services
- Security
- High Availability
- Disaster Recovery
- Environment strategy

---

# 2. Physical Architecture Objectives

The deployment architecture must satisfy the following enterprise requirements.

## Functional

- Reliable document ingestion
- High-performance evidence retrieval
- AI orchestration
- Enterprise integrations
- Human review
- Secure publishing

## Non-Functional

- High Availability
- Horizontal Scalability
- Fault Tolerance
- Disaster Recovery
- Security
- Compliance
- Monitoring
- Cost Optimization

---

# 3. Azure Deployment Overview

The platform is deployed entirely on Microsoft Azure.

```

                     Users
                        │
                Microsoft Entra ID
                        │
                  React Web Portal
                        │
                 Azure Application Gateway
                        │
                 FastAPI API Gateway
                        │
                Azure Kubernetes Service
                        │
     ------------------------------------------------
     │         │         │        │       │
 Evidence  Retrieval  Authoring  QA   Review ...
     │         │         │        │
     -------------------------------
                 │
             LangGraph
                 │
        -----------------------
        │          │          │
 Azure OpenAI   Claude   Gemini
                 │
      ------------------------
      │      │       │       │
 Blob  PostgreSQL pgvector Neo4j
                 │
       Azure Service Bus
                 │
 Enterprise Systems

```

---

# 4. Azure Subscription Layout

The platform is deployed within a dedicated Azure Subscription.

Recommended structure:

```

Azure Tenant

↓

Azure Subscription

↓

Resource Groups

↓

Azure Resources

```

---

# 5. Resource Group Strategy

Separate Resource Groups by responsibility.

```

rg-platform-network

rg-platform-compute

rg-platform-storage

rg-platform-data

rg-platform-monitoring

rg-platform-security

rg-platform-ai

rg-platform-integration

```

Benefits

- Easier cost tracking
- Independent deployments
- Better RBAC
- Operational isolation

---

# 6. Networking Architecture

The platform uses a Virtual Network (VNet).

```

Virtual Network

│

├── AKS Subnet

├── Database Subnet

├── Private Endpoint Subnet

├── Integration Subnet

└── Bastion Subnet

```

Private networking is preferred wherever possible.

Public endpoints are minimized.

---

# 7. Compute Architecture

Primary compute platform

Azure Kubernetes Service (AKS)

Every business service runs as an independent container.

Examples

```

AKS

│

├── evidence-service

├── retrieval-service

├── authoring-service

├── quality-service

├── safety-service

├── reviewer-service

├── governance-service

└── integration-service

```

Benefits

- Independent deployment
- Independent scaling
- Fault isolation

---

# 8. AI Compute Layer

LangGraph runs inside AKS.

LLM providers remain external.

```

LangGraph

│

├── Azure OpenAI

├── Claude

└── Gemini

```

LLM adapters abstract provider-specific APIs.

The application never depends directly on any single provider.

---

# 9. Storage Architecture

## Azure Blob Storage

Stores

- Clinical documents
- PDFs
- Word documents
- Templates
- Generated outputs
- Review artifacts

Containers

```

raw-documents

processed-documents

templates

generated-documents

review-artifacts

exports

```

---

# 10. Database Architecture

## PostgreSQL

Stores

- Users
- Projects
- Metadata
- Reviews
- Workflow state
- Audit references

---

## pgvector

Stores

- Embeddings
- Chunk vectors
- Semantic search index

---

## Neo4j

Stores

- Clinical knowledge graph
- Study relationships
- Drug relationships
- Entity graph

---

## Redis

Stores

- Sessions
- Cache
- Workflow state
- Temporary results

---

# 11. Document Intelligence

Azure AI Document Intelligence performs

- OCR
- Table extraction
- Key-value extraction
- Layout detection
- Section detection

Outputs are forwarded to the Evidence Platform.

---

# 12. Messaging Architecture

Azure Service Bus enables asynchronous communication.

Major Events

```

DocumentUploaded

OCRCompleted

EvidenceExtracted

EmbeddingsGenerated

DraftCreated

QCCompleted

ReviewApproved

SubmissionPublished

```

Benefits

- Loose coupling
- Scalability
- Reliability

---

# 13. Security Architecture

Authentication

Microsoft Entra ID

Authorization

Role-Based Access Control (RBAC)

Secrets

Azure Key Vault

Encryption

TLS 1.2+

Storage Encryption

AES-256

Private Endpoints are used for

- Blob Storage
- PostgreSQL
- Key Vault

---

# 14. Monitoring Architecture

Azure Monitor collects

- Metrics
- Logs
- Alerts

Application Insights provides

- Request tracing
- Dependency tracking
- Exceptions
- Performance monitoring

OpenTelemetry provides

- Distributed tracing
- Service correlation

---

# 15. High Availability

Every critical component is redundant.

Examples

AKS

Multiple Nodes

PostgreSQL

Zone Redundant

Blob Storage

GRS

Service Bus

Geo Recovery

Application Gateway

Multiple Instances

No single point of failure exists.

---

# 16. Disaster Recovery

Backups

Daily

Retention

30–90 days

Blob Versioning

Enabled

Database Point-in-Time Restore

Enabled

Infrastructure

Recreated using Infrastructure as Code.

---

# 17. Scalability

The platform scales horizontally.

Examples

High document uploads

↓

Scale Evidence Platform

Heavy retrieval

↓

Scale Retrieval Platform

Large review activity

↓

Scale Reviewer Platform

Heavy AI generation

↓

Scale Authoring Platform

Each service scales independently.

---

# 18. Environment Strategy

Four isolated environments.

```

Development

↓

QA

↓

UAT

↓

Production

```

Each environment has

- Independent databases
- Independent storage
- Independent AKS namespaces
- Independent monitoring
- Independent secrets

Production data never enters Development.

---

# 19. Deployment Topology

```

Users

↓

React Portal

↓

Application Gateway

↓

AKS Cluster

↓

FastAPI APIs

↓

LangGraph

↓

Business Services

↓

Azure Services

↓

Enterprise Systems

```

Every request follows this deployment path.

---

# 20. Mapping the Eight Epics

| Epic | Primary Azure Services |
|------|-------------------------|
| Evidence Platform | Blob Storage, Document Intelligence, PostgreSQL |
| Governed Retrieval | PostgreSQL, pgvector, Neo4j, Redis |
| AI Authoring | LangGraph, Azure OpenAI, AKS |
| Quality Platform | AKS, PostgreSQL |
| Safety Narrative | LangGraph, PostgreSQL |
| Reviewer Workflow | PostgreSQL, Blob Storage |
| AI Governance | Application Insights, Azure Monitor |
| Enterprise Integration | Service Bus, Logic Apps (optional), API Management (optional) |

---

# 21. Physical Architecture Principles

The deployment architecture follows these rules.

- Every service is containerized.
- Every service is independently deployable.
- No shared database schema.
- Private networking by default.
- Secrets stored only in Key Vault.
- Infrastructure defined as code.
- All services emit telemetry.
- Every component supports horizontal scaling.

---

# 22. Future Expansion

The physical architecture supports future capabilities without redesign.

Examples

- Multi-region deployment
- Global document repositories
- GPU node pools for local AI models
- Additional LLM providers
- AI evaluation clusters
- Enterprise data lake integration
- Regulatory submission automation

---

# 23. Summary

The Medical Regulatory AI Platform is deployed as a cloud-native, containerized, microservice-based application on Microsoft Azure.

Each Epic is independently deployable, horizontally scalable, securely isolated, and integrated through Azure-native services such as Blob Storage, PostgreSQL, Service Bus, Key Vault, Azure Monitor, and AKS.

This deployment architecture provides the reliability, scalability, security, and compliance required for enterprise-grade regulated medical writing.