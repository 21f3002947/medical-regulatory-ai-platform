# Medical Regulatory AI Platform

# 04 – Agent Tools

**Document ID:** AA-004

**Version:** 1.0

**Status:** Draft

**Owner:** Lily Sinha

---

# 1. Purpose

This document defines the Tool Architecture used by AI agents within the Medical Regulatory AI Platform.

Tools provide a standardized interface between AI agents and the underlying business microservices.

Agents never:

- Query databases directly
- Call Azure SDKs directly
- Invoke LLMs directly
- Access enterprise systems directly

Instead, agents invoke tools.

Tools invoke business services.

Business services execute domain logic.

---

# 2. Why Tool-Based Architecture?

The platform separates:

```
Decision Making

↓

AI Agent

↓

Tool

↓

Business Service

↓

Database / Azure / External Systems
```

Benefits include:

- Better maintainability
- Easier testing
- Provider independence
- Security enforcement
- Auditability
- Reusability
- Standardized interfaces

---

# 3. Tool Design Principles

Every tool must:

- Perform one business function
- Be stateless
- Validate input
- Enforce authorization
- Handle failures gracefully
- Log execution
- Return structured responses
- Never contain business rules

Business rules remain in microservices.

---

# 4. Tool Categories

The platform groups tools into functional categories.

### Evidence Tools

- Upload Document
- Retrieve Document
- Extract Metadata
- Retrieve Evidence
- Generate Citations

---

### Retrieval Tools

- Semantic Search
- Hybrid Search
- Keyword Search
- Template Search
- Knowledge Graph Search

---

### Authoring Tools

- Build Prompt
- Generate Draft
- Generate Section
- Regenerate Section
- Assemble Document

---

### Quality Tools

- Validate Citations
- Validate Numbers
- Validate Tables
- Validate Terminology
- Generate QC Report

---

### Safety Tools

- Build Timeline
- Extract Adverse Events
- Generate Narrative
- Validate Narrative

---

### Reviewer Tools

- Submit Review
- Assign Reviewer
- Approve Draft
- Reject Draft
- Retrieve Comments

---

### Governance Tools

- Evaluate Groundedness
- Detect Hallucinations
- Audit Prompt
- Audit Model
- Generate Compliance Report

---

### Integration Tools

- Publish Document
- Export PDF
- Export DOCX
- Notify Users
- Submit to Veeva

---

# 5. Tool Registry

Every tool follows a common contract.

| Tool | Agent | Service |
|-------|-------|----------|
| UploadDocumentTool | Evidence Agent | Evidence Service |
| RetrieveEvidenceTool | Retrieval Agent | Retrieval Service |
| BuildPromptTool | Authoring Agent | Authoring Service |
| GenerateDraftTool | Authoring Agent | Authoring Service |
| ValidateDraftTool | Quality Agent | Quality Service |
| GenerateNarrativeTool | Safety Agent | Safety Service |
| SubmitReviewTool | Reviewer Agent | Reviewer Service |
| EvaluateAITool | Governance Agent | Governance Service |
| PublishDocumentTool | Integration Agent | Integration Service |

---

# 6. Tool Execution Lifecycle

Every tool follows the same lifecycle.

```
Agent

↓

Tool Invocation

↓

Input Validation

↓

Authorization

↓

Business Service

↓

Database / Azure / External System

↓

Response

↓

Agent
```

---

# 7. Standard Tool Interface

Every tool exposes a standard interface.

Example

```
Tool Name

Description

Owning Agent

Business Service

Input

Output

Authorization

Retry Policy

Timeout

Published Events

Consumed Events
```

This standardization simplifies implementation and testing.

---

# 8. Evidence Tools

## UploadDocumentTool

Purpose

Upload clinical source documents.

Calls

Evidence Service

Input

- Study ID
- Project ID
- File
- Metadata

Output

- Document ID
- Blob Location

Published Event

DocumentUploaded

---

## RetrieveEvidenceTool

Purpose

Retrieve structured evidence.

Calls

Retrieval Service

Input

- User Query
- Study ID
- Filters

Output

Evidence Package

Published Event

EvidenceRetrieved

---

## CitationTool

Purpose

Generate evidence citations.

Calls

Evidence Service

Output

Structured Citation

---

# 9. Retrieval Tools

## SemanticSearchTool

Calls

Retrieval Service

Uses

pgvector

Output

Semantic Results

---

## HybridSearchTool

Uses

- pgvector
- PostgreSQL
- Neo4j

Returns

Evidence Package

---

## KnowledgeGraphTool

Calls

Neo4j

Returns

Medical relationships

---

# 10. Authoring Tools

## BuildPromptTool

Purpose

Construct LLM prompt.

Inputs

- Evidence
- Template
- User Request

Returns

Prompt

---

## GenerateDraftTool

Purpose

Generate medical draft.

Calls

Authoring Service

External

Azure OpenAI

Claude

Gemini

Returns

Generated Draft

---

## AssembleDocumentTool

Purpose

Combine generated sections.

Returns

Complete Draft

---

# 11. Quality Tools

## ValidateCitationTool

Checks

Citation completeness

---

## ValidateNumbersTool

Checks

Numerical consistency

---

## ValidateTablesTool

Checks

Table-to-text consistency

---

## ValidateTerminologyTool

Checks

ICD

SNOMED

MedDRA

RxNorm

---

## GenerateQCReportTool

Returns

Validation Report

---

# 12. Safety Tools

## TimelineTool

Creates

Patient timeline

---

## AdverseEventTool

Extracts

Adverse events

---

## GenerateNarrativeTool

Generates

Patient narrative

---

## ValidateNarrativeTool

Performs

Medical validation

---

# 13. Reviewer Tools

## AssignReviewerTool

Assigns

Medical Reviewer

---

## SubmitReviewTool

Stores

Comments

---

## ApprovalTool

Updates

Workflow State

---

## RetrieveCommentsTool

Returns

Review comments

---

# 14. Governance Tools

## GroundednessTool

Measures

Evidence grounding

---

## HallucinationTool

Detects

Unsupported statements

---

## PromptAuditTool

Evaluates

Prompt version

---

## ModelAuditTool

Evaluates

LLM version

---

## ComplianceTool

Generates

Compliance Report

---

# 15. Integration Tools

## PublishTool

Publishes

Approved document

---

## ExportPDFTool

Generates

PDF

---

## ExportWordTool

Generates

DOCX

---

## NotificationTool

Sends

Email

Teams

Workflow notifications

---

## VeevaTool

Publishes

Submission package

---

# 16. Tool Security

Every tool performs:

- JWT validation
- RBAC verification
- Input validation
- Audit logging

Sensitive operations require elevated permissions.

---

# 17. Retry Policy

Retryable tools

- Retrieval
- AI Generation
- Enterprise Publishing

Non-retryable tools

- Human Approval
- Manual Review

Retry policy

```
Attempt

↓

Retry 1

↓

Retry 2

↓

Retry 3

↓

Failure
```

---

# 18. Error Handling

Every tool returns standardized errors.

Example

```
ValidationError

AuthorizationError

BusinessRuleError

InfrastructureError

TimeoutError

ServiceUnavailable
```

Agents decide how to respond.

---

# 19. Tool Telemetry

Every execution records:

- Tool Name
- Agent
- Workflow ID
- User
- Start Time
- End Time
- Duration
- Status
- Error (if any)

Telemetry is sent to:

- Azure Monitor
- Application Insights

---

# 20. Tool Versioning

Each tool maintains:

- Version
- Release Date
- API Contract
- Compatible Services

Breaking changes require version increments.

---

# 21. Tool Mapping by Epic

| Epic | Primary Tools |
|------|---------------|
| Evidence | Upload, Metadata, Citation |
| Retrieval | Semantic Search, Hybrid Search |
| Authoring | Prompt Builder, Draft Generator |
| Quality | Validation Tools |
| Safety | Timeline, Narrative |
| Reviewer | Approval, Comments |
| Governance | Groundedness, Hallucination |
| Integration | Publish, Export |

---

# 22. Future Tool Expansion

Future tools may include:

- Literature Search Tool
- Regulatory Intelligence Tool
- Label Comparison Tool
- Clinical Trial Comparison Tool
- Prompt Optimization Tool
- Medical Coding Tool
- Translation Tool
- Analytics Tool

The architecture allows new tools to be added without modifying existing agents.

---

# 23. Best Practices

- Keep tools focused on one responsibility.
- Do not embed business rules in tools.
- Use tools as stable interfaces.
- Return structured responses.
- Emit telemetry.
- Validate inputs.
- Handle retries consistently.
- Keep tools reusable across workflows.

---

# 24. Summary

Agent Tools provide the execution interface between AI agents and the platform's business services.

By isolating decision-making (Agents), execution (Tools), business logic (Microservices), and infrastructure (Azure), the platform achieves modularity, scalability, maintainability, and regulatory compliance.

This Tool Architecture establishes the implementation contract that future LangGraph nodes and microservices will follow.