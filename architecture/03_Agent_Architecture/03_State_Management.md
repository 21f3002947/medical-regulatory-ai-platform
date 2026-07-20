# Medical Regulatory AI Platform

# 03 – State Management

**Document ID:** AA-003

**Version:** 1.0

**Status:** Draft

**Owner:** Lily Sinha

---

# 1. Purpose

This document defines how workflow state is created, managed, persisted, recovered, and audited within the Medical Regulatory AI Platform.

State Management is one of the most critical aspects of the platform because document authoring workflows may span:

- Minutes
- Hours
- Days
- Multiple reviewers
- Multiple AI agents

The system must support pausing, resuming, retrying, and auditing workflows without losing context.

---

# 2. Why State Management?

Unlike a traditional request-response application, regulatory document generation is a long-running workflow involving multiple independent business capabilities.

Examples include:

- Evidence extraction
- Semantic retrieval
- AI authoring
- Human review
- Quality validation
- Governance evaluation
- Enterprise publishing

Each step produces information required by downstream agents.

A centralized workflow state ensures all participants operate on the same source of truth.

---

# 3. State Management Principles

The workflow state must be:

- Persistent
- Recoverable
- Versioned
- Immutable where required
- Auditable
- Secure
- Extensible
- Shared across agents
- Independent of individual services

---

# 4. High-Level State Lifecycle

```
Workflow Created

↓

State Initialized

↓

Evidence Added

↓

Retrieval Completed

↓

Draft Generated

↓

Quality Validated

↓

Reviewer Approval

↓

Governance Evaluation

↓

Enterprise Publication

↓

Workflow Archived
```

---

# 5. Workflow State Structure

Each workflow maintains a single shared state.

Example:

```python
WorkflowState

workflow_id

project_id

study_id

document_type

workflow_type

status

current_agent

next_agent

created_by

created_at

updated_at

workflow_version

retry_count

approval_required

approval_status

source_documents

evidence

retrieved_chunks

embeddings

prompt

prompt_version

generated_sections

validation_results

review_comments

governance_results

published_location

audit_history
```

Every agent can read this state.

Only authorized agents update relevant sections.

---

# 6. State Categories

The workflow state consists of multiple logical sections.

## Workflow Metadata

Stores:

- Workflow ID
- Project
- User
- Status
- Timestamps

---

## Source Documents

Stores:

- Uploaded files
- Blob locations
- Document versions
- Metadata

---

## Evidence

Stores:

- Evidence IDs
- Citations
- Confidence
- Medical concepts
- Provenance

---

## Retrieval

Stores:

- Search queries
- Retrieved chunks
- Ranking
- Metadata

---

## Prompt

Stores:

- Prompt template
- Prompt version
- User request
- Context window

---

## Generated Content

Stores:

- Sections
- Citations
- Generated text
- Confidence

---

## Validation

Stores:

- QC results
- Citation validation
- Numeric validation
- Medical terminology checks

---

## Review

Stores:

- Reviewer assignments
- Comments
- Approval history
- Revisions

---

## Governance

Stores:

- Groundedness
- Hallucination score
- Prompt version
- Model version

---

## Publication

Stores:

- Export status
- Enterprise repository
- Submission package

---

# 7. State Ownership

Each agent owns only part of the workflow state.

| Agent | State Owned |
|---------|-------------|
| Supervisor | Workflow Metadata |
| Evidence Agent | Evidence |
| Retrieval Agent | Retrieval |
| Authoring Agent | Generated Content |
| Quality Agent | Validation |
| Reviewer Agent | Review |
| Governance Agent | Governance |
| Integration Agent | Publication |

This prevents accidental modification of unrelated data.

---

# 8. State Transitions

Typical transitions:

```
Initialized

↓

Evidence Ready

↓

Retrieval Complete

↓

Draft Generated

↓

Validation Passed

↓

Under Review

↓

Approved

↓

Published

↓

Completed
```

Each transition is recorded.

---

# 9. Checkpointing

After every major step, the workflow state is checkpointed.

Example:

```
Evidence Completed

↓

Checkpoint

↓

Retrieval Completed

↓

Checkpoint

↓

Authoring Completed

↓

Checkpoint
```

Checkpoints prevent restarting from the beginning.

---

# 10. Workflow Recovery

If a workflow fails:

```
Restart

↓

Load Latest Checkpoint

↓

Restore State

↓

Resume Execution
```

Only unfinished tasks are re-executed.

---

# 11. Human Approval State

The workflow pauses when reviewer approval is required.

State contains:

- Reviewer ID
- Assignment Time
- Comments
- Decision
- Decision Timestamp

Execution resumes only after approval or rejection.

---

# 12. Retry Management

Each workflow tracks retry information.

```text
retry_count

last_retry_time

retry_reason

max_retries
```

Retries are used only for transient failures.

Examples:

- Timeout
- Temporary network failure
- LLM provider unavailable

---

# 13. Audit History

Every workflow action creates an audit entry.

Example:

```
Evidence Retrieved

↓

Prompt Generated

↓

Draft Created

↓

QC Passed

↓

Approved

↓

Published
```

Each entry records:

- User
- Agent
- Timestamp
- Action
- Previous State
- New State

---

# 14. State Persistence

Workflow state is distributed across platform storage.

| Data | Storage |
|--------|---------|
| Metadata | PostgreSQL |
| Workflow State | PostgreSQL |
| Documents | Azure Blob Storage |
| Embeddings | pgvector |
| Knowledge Graph | Neo4j |
| Cache | Redis |
| Audit Logs | PostgreSQL + Azure Monitor |

---

# 15. State Security

Workflow state is protected using:

- Microsoft Entra ID
- RBAC
- TLS encryption
- Azure Key Vault
- Immutable audit logs

Sensitive fields are encrypted.

---

# 16. State Versioning

Every update creates a new state version.

```
Version 1

↓

Version 2

↓

Version 3

↓

Version 4
```

Historical versions remain available for audit purposes.

---

# 17. Concurrency Control

Multiple users may participate in a workflow.

Examples:

- Medical Writer
- Reviewer
- QC Reviewer
- Administrator

Concurrency is managed using optimistic locking and workflow version numbers.

Conflicting updates are rejected and require reload.

---

# 18. Long-Running Workflow Support

The platform supports workflows lasting several days.

State remains durable even if:

- Pods restart
- AKS scales
- Services redeploy
- Users log out

Execution resumes from the latest checkpoint.

---

# 19. LangGraph Integration

LangGraph reads and updates the workflow state after each node execution.

```
Current State

↓

Agent

↓

Updated State

↓

Checkpoint

↓

Next Agent
```

LangGraph never stores business logic inside the state.

---

# 20. State Events

Important events include:

- WorkflowStarted
- WorkflowPaused
- WorkflowResumed
- StateUpdated
- ApprovalRequested
- ApprovalReceived
- WorkflowCompleted
- WorkflowFailed

Events are published via Azure Service Bus.

---

# 21. Mermaid State Diagram

```mermaid
stateDiagram-v2

[*] --> Initialized

Initialized --> EvidenceReady

EvidenceReady --> RetrievalCompleted

RetrievalCompleted --> DraftGenerated

DraftGenerated --> ValidationPassed

ValidationPassed --> UnderReview

UnderReview --> Approved

UnderReview --> Rejected

Rejected --> DraftGenerated

Approved --> GovernanceCompleted

GovernanceCompleted --> Published

Published --> Completed

Completed --> [*]
```

---

# 22. Implementation Guidelines

Future implementation should use:

- Pydantic models for WorkflowState
- LangGraph StateGraph
- PostgreSQL for durable workflow state
- Redis for temporary caching
- Azure Blob Storage for document references
- OpenTelemetry for state transition tracing

State models should be version-controlled to maintain backward compatibility.

---

# 23. Best Practices

- Keep state minimal but sufficient.
- Store references to large documents instead of document contents.
- Never duplicate evidence unnecessarily.
- Validate state before every transition.
- Emit telemetry for every update.
- Encrypt sensitive information.
- Record all transitions for audit.

---

# 24. Summary

State Management is the backbone of the Medical Regulatory AI Platform.

It enables long-running, evidence-driven workflows by providing a durable, auditable, and recoverable shared state that coordinates AI agents, business services, human reviewers, and enterprise integrations.

This design ensures that every regulatory document can be generated, reviewed, and published with complete traceability and resilience.