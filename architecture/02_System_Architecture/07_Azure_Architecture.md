# Medical Regulatory AI Platform

# 07 – Azure Architecture

**Document ID:** SA-007

**Version:** 1.0

**Status:** Draft

**Owner:** Lily Sinha

---

# 1. Purpose

This document defines the Microsoft Azure architecture for the Medical Regulatory AI Platform.

It specifies how Azure services are used to implement the logical and physical architecture while ensuring:

- Scalability
- High Availability
- Security
- Regulatory Compliance
- Performance
- Cost Optimization
- Disaster Recovery

Azure is the primary cloud platform hosting all application services, AI workflows, storage, databases, monitoring, and enterprise integrations.

---

# 2. Azure Architecture Principles

The Azure implementation follows these principles:

- Cloud-native design
- Infrastructure as Code (Terraform/Bicep)
- Least privilege security
- Zero Trust networking
- Private connectivity by default
- Managed services over self-managed infrastructure
- Event-driven architecture
- Horizontal scalability
- Immutable infrastructure
- Full observability

---

# 3. Azure Service Inventory

| Azure Service | Purpose | Used By |
|--------------|---------|----------|
| Azure Kubernetes Service (AKS) | Host backend microservices | All Epics |
| Azure Blob Storage | Store source and generated documents | Evidence, Reviewer |
| Azure AI Document Intelligence | OCR, document parsing | Evidence Platform |
| Azure Database for PostgreSQL | Transactional database | All Epics |
| Azure Cache for Redis | Session & caching | Retrieval |
| Azure Service Bus | Event-driven messaging | All Epics |
| Azure Key Vault | Secrets management | All Services |
| Microsoft Entra ID | Authentication & RBAC | Entire Platform |
| Azure Monitor | Metrics & Alerts | Entire Platform |
| Application Insights | Tracing & Telemetry | All Services |
| Azure Container Registry (ACR) | Store Docker images | CI/CD |
| Azure Application Gateway | Entry point & WAF | Frontend |
| Azure DNS | Domain resolution | Platform |
| Azure Log Analytics | Centralized logging | Operations |

---

# 4. Azure Environment Strategy

Separate environments are maintained for each stage of the software lifecycle.

```
Development
      ↓
QA
      ↓
UAT
      ↓
Production
```

Each environment has:

- Independent AKS namespace or cluster
- Separate PostgreSQL database
- Separate Blob Storage account
- Separate Key Vault
- Separate Service Bus namespace
- Independent monitoring resources

Production data is never used in Development.

---

# 5. Resource Group Organization

```
rg-network
rg-compute
rg-storage
rg-database
rg-ai
rg-monitoring
rg-security
rg-integration
```

Benefits:

- Cost visibility
- RBAC separation
- Independent deployments
- Simplified maintenance

---

# 6. Compute Architecture

## Azure Kubernetes Service (AKS)

AKS hosts all backend microservices.

Each service runs in its own deployment.

```
AKS Cluster

├── evidence-service
├── retrieval-service
├── authoring-service
├── quality-service
├── safety-service
├── reviewer-service
├── governance-service
└── integration-service
```

AKS also hosts:

- LangGraph orchestration engine
- FastAPI APIs
- Background workers
- Scheduled jobs

---

# 7. Container Registry

Azure Container Registry stores:

- Microservice images
- LangGraph images
- Background worker images

CI/CD pushes images into ACR before deployment.

---

# 8. Storage Architecture

## Azure Blob Storage

Blob containers:

```
raw-documents

processed-documents

templates

generated-documents

review-artifacts

submission-packages

logs

exports
```

Blob Storage stores:

- CSR documents
- Protocols
- SAPs
- TLFs
- PDFs
- Word documents
- Review versions

Versioning is enabled.

Soft delete is enabled.

Lifecycle management archives old documents.

---

# 9. Database Architecture

## PostgreSQL

Stores:

- Users
- Projects
- Metadata
- Workflow state
- Review history
- Audit references

Each service owns its schema.

---

## pgvector

Stores:

- Embeddings
- Vector indexes
- Semantic retrieval data

---

## Neo4j

Stores:

- Medical knowledge graph
- Drug relationships
- Disease hierarchy
- Study relationships

---

## Redis

Stores:

- User sessions
- Cached retrieval
- Workflow cache
- Temporary state

---

# 10. AI Services

## Azure AI Document Intelligence

Processes:

- OCR
- Table extraction
- Layout detection
- Form recognition
- Section identification

Output is consumed by the Evidence Platform.

---

## Azure OpenAI

Primary LLM provider.

Responsibilities:

- Draft generation
- Summarization
- Medical writing
- Section completion

Other providers (Claude, Gemini) are integrated through adapter services.

---

# 11. Messaging Architecture

Azure Service Bus enables asynchronous communication.

Primary events:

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

Service Bus ensures loose coupling and reliable delivery.

---

# 12. Networking

Virtual Network (VNet):

```
VNet

├── AKS Subnet
├── Database Subnet
├── Private Endpoint Subnet
├── Integration Subnet
└── Management Subnet
```

Private Endpoints are used for:

- Blob Storage
- PostgreSQL
- Key Vault
- Azure AI services

Public exposure is limited to Application Gateway.

---

# 13. Security

## Identity

Microsoft Entra ID

Supports:

- SSO
- Multi-Factor Authentication
- Role-Based Access Control

---

## Secrets

Azure Key Vault stores:

- Database passwords
- API Keys
- LLM credentials
- Service Bus connection strings
- Storage keys

No secrets are stored in code.

---

## Encryption

- TLS 1.2+ for data in transit
- AES-256 for data at rest
- Managed identities where possible

---

# 14. Monitoring & Observability

Azure Monitor collects:

- CPU
- Memory
- Disk
- Network
- Availability

Application Insights captures:

- Request traces
- Exceptions
- Dependencies
- Latency
- User sessions

Log Analytics aggregates logs for troubleshooting and compliance.

---

# 15. Backup & Disaster Recovery

## PostgreSQL

- Daily backups
- Point-in-time restore

## Blob Storage

- Versioning
- Geo-redundant storage (GRS)

## Key Vault

- Backup enabled

## AKS

- Infrastructure recreated using Terraform/Bicep
- Application images restored from ACR

---

# 16. Cost Optimization

Development:

- Small AKS node pools
- Lower database SKU
- Reduced monitoring retention

Production:

- Autoscaling AKS
- Premium PostgreSQL
- Geo-redundant storage
- Full monitoring
- Higher Service Bus SKU

Reserved instances should be considered for long-running production workloads.

---

# 17. Azure Services by Epic

| Epic | Azure Services |
|------|----------------|
| Evidence Platform | Blob Storage, AI Document Intelligence, PostgreSQL |
| Governed Retrieval | PostgreSQL, pgvector, Redis, Neo4j |
| AI Authoring | AKS, Azure OpenAI, LangGraph |
| Quality Assurance | AKS, PostgreSQL |
| Safety Narrative | AKS, PostgreSQL, Neo4j |
| Reviewer Workflow | PostgreSQL, Blob Storage |
| AI Governance | Azure Monitor, Application Insights, Log Analytics |
| Enterprise Integration | Service Bus, API Management (optional), Logic Apps (optional) |

---

# 18. High Availability

- Multi-node AKS cluster
- Zone-redundant PostgreSQL
- Geo-redundant Blob Storage
- Redundant Application Gateway
- Autoscaling enabled for microservices

No single point of failure should exist for production workloads.

---

# 19. Future Enhancements

The architecture is designed to support:

- Multi-region deployment
- GPU node pools for local AI models
- Azure AI Search (optional hybrid retrieval)
- Azure Event Grid integration
- Azure Machine Learning pipelines
- Azure Data Lake for analytics
- Enterprise data warehouse integration

---

# 20. Summary

Microsoft Azure provides the foundational infrastructure for the Medical Regulatory AI Platform.

By combining managed Azure services with a microservice architecture, LangGraph orchestration, and evidence-first AI workflows, the platform achieves scalability, security, operational efficiency, and regulatory compliance.

The Azure architecture is intentionally modular, allowing new business capabilities, AI providers, and enterprise integrations to be introduced with minimal impact on existing components.