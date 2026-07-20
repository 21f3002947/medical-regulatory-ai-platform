# Medical Regulatory AI Platform

# 01 – Agent Overview

**Document ID:** AA-001

**Version:** 1.0

**Status:** Draft

**Owner:** Lily Sinha

---

# 1. Purpose

This document introduces the Agent Architecture of the Medical Regulatory AI Platform.

The platform uses a **Multi-Agent System (MAS)** orchestrated by **LangGraph** to automate evidence-driven medical and regulatory writing workflows.

Unlike a traditional chatbot, the platform consists of multiple specialized AI agents that collaborate to accomplish complex tasks such as evidence retrieval, document generation, quality validation, reviewer collaboration, governance, and enterprise publishing.

Each AI agent has a well-defined responsibility and collaborates with business microservices while maintaining complete traceability, explainability, and regulatory compliance.

---

# 2. Why Agentic AI?

Medical and regulatory writing involves multiple independent activities that require different expertise.

Examples include:

- Understanding the user's request
- Finding approved evidence
- Retrieving relevant clinical data
- Writing document sections
- Validating numerical values
- Verifying citations
- Generating patient narratives
- Managing human review
- Recording governance information
- Publishing approved documents

Attempting to perform all of these tasks with a single prompt or a single LLM leads to:

- Poor maintainability
- Increased hallucinations
- Lack of traceability
- Difficult debugging
- Limited scalability

Instead, the platform decomposes the work into specialized AI agents.

---

# 3. Agent Architecture Philosophy

The platform follows the principle:

> **Agents Think. Services Execute. Humans Approve.**

This means:

- Agents make workflow decisions.
- Microservices execute business logic.
- Azure services provide infrastructure.
- Humans make final regulatory decisions.

AI assists medical writers but never replaces regulatory reviewers.

---

# 4. High-Level Agent Architecture

```
Medical Writer
       │
       ▼
FastAPI API Gateway
       │
       ▼
LangGraph Supervisor Agent
       │
       ├───────────────────────────────────────────────┐
       │                                               │
       ▼                                               ▼
Evidence Agent                               Workflow Manager
       │
       ▼
Retrieval Agent
       │
       ▼
Authoring Agent
       │
       ▼
Quality Agent
       │
       ▼
Safety Agent (Optional)
       │
       ▼
Reviewer Agent
       │
       ▼
Governance Agent
       │
       ▼
Integration Agent
       │
       ▼
Enterprise Systems
```

The Supervisor Agent coordinates all workflow execution.

---

# 5. Agent Responsibilities

Each agent has a single business responsibility.

| Agent | Responsibility |
|--------|----------------|
| Supervisor Agent | Workflow planning and orchestration |
| Evidence Agent | Evidence extraction and preparation |
| Retrieval Agent | Evidence retrieval |
| Authoring Agent | Medical document generation |
| Quality Agent | Validation and quality checks |
| Safety Agent | Patient narrative generation |
| Reviewer Agent | Human review workflow |
| Governance Agent | AI evaluation and compliance |
| Integration Agent | Enterprise publishing |

This design follows the Single Responsibility Principle.

---

# 6. Mapping Agents to the Eight Epics

The Agent Architecture aligns directly with the platform's business architecture.

| Epic | Primary Agent |
|------|---------------|
| Evidence Platform | Evidence Agent |
| Governed Retrieval Platform | Retrieval Agent |
| AI Authoring Platform | Authoring Agent |
| Quality Assurance Platform | Quality Agent |
| Safety Narrative Platform | Safety Agent |
| Reviewer Workflow Platform | Reviewer Agent |
| AI Governance Platform | Governance Agent |
| Enterprise Integration Platform | Integration Agent |

This one-to-one mapping simplifies development, testing, and maintenance.

---

# 7. Role of the Supervisor Agent

The Supervisor Agent is the central orchestrator of the platform.

Responsibilities include:

- Understanding user intent
- Planning workflow execution
- Selecting the required agents
- Managing workflow state
- Coordinating execution order
- Handling retries
- Managing failures
- Invoking human approval when required
- Completing workflows

The Supervisor Agent does **not** generate medical content.

Its role is orchestration.

---

# 8. Role of LangGraph

LangGraph is the workflow orchestration framework.

Responsibilities include:

- Agent orchestration
- Workflow execution
- Shared state management
- Conditional routing
- Parallel execution
- Retry policies
- Human approval checkpoints
- Workflow persistence
- Recovery after failures

LangGraph does not contain business rules.

Business rules remain inside the microservices.

---

# 9. Relationship with Microservices

AI agents never implement business logic.

Instead, they invoke tools that call business microservices.

```
Agent

↓

Tool

↓

Microservice

↓

Database

↓

Response

↓

Agent
```

For example:

Authoring Agent

↓

Generate Draft Tool

↓

Authoring Service

↓

LLM Provider

↓

Generated Draft

This separation improves modularity and testability.

---

# 10. Agent Communication Model

Agents communicate indirectly through the shared LangGraph workflow state.

They do not communicate directly with each other.

```
Evidence Agent

↓

Shared Workflow State

↓

Retrieval Agent

↓

Shared Workflow State

↓

Authoring Agent

↓

Shared Workflow State

↓

Quality Agent
```

This approach simplifies orchestration and avoids tight coupling.

---

# 11. Shared Workflow State

Each workflow maintains a shared state containing:

- User request
- Workflow ID
- Project ID
- Document metadata
- Retrieved evidence
- Generated draft
- Validation results
- Reviewer comments
- Approval status
- Governance metrics
- Execution history

All agents read from and update this shared state.

---

# 12. Tool-Based Architecture

Agents interact with the platform using tools.

Typical tools include:

- Upload Document Tool
- Retrieve Evidence Tool
- Search Knowledge Tool
- Generate Draft Tool
- Validate Draft Tool
- Generate Narrative Tool
- Submit for Review Tool
- Publish Document Tool

Tools act as adapters between agents and microservices.

---

# 13. Human-in-the-Loop

The platform enforces mandatory human review for regulated content.

Human approval is required before:

- CSR publication
- Protocol approval
- Clinical summaries
- Patient narratives
- Regulatory submissions

Agents pause execution until reviewer decisions are available.

---

# 14. Agent Lifecycle

Every agent follows the same lifecycle.

```
Receive Task

↓

Read Workflow State

↓

Plan Action

↓

Invoke Required Tool

↓

Receive Response

↓

Update Workflow State

↓

Return Control
```

This lifecycle ensures predictable execution across all agents.

---

# 15. Benefits of Multi-Agent Architecture

Compared with a single-agent approach, the platform provides:

- Better scalability
- Modular design
- Easier debugging
- Lower hallucination risk
- Better explainability
- Independent testing
- Workflow reuse
- Easier maintenance
- Stronger governance
- Improved regulatory compliance

---

# 16. Future Agent Expansion

The architecture allows additional agents to be introduced without changing existing workflows.

Examples include:

- Medical Terminology Agent
- Knowledge Graph Agent
- Analytics Agent
- Prompt Optimization Agent
- Submission Intelligence Agent
- Regulatory Intelligence Agent
- Clinical Trial Comparison Agent
- Literature Review Agent

Each new agent integrates through LangGraph while respecting existing architecture principles.

---

# 17. Relationship with Other Architecture Documents

This document should be read together with:

- 02_System_Architecture/03_Logical_Architecture.md
- 02_System_Architecture/05_Microservices.md
- 02_System_Architecture/06_Data_Flow.md
- 02_System_Architecture/07_Azure_Architecture.md

Together, these documents describe how AI orchestration, business services, data flow, and cloud infrastructure work as a unified platform.

---

# 18. Summary

The Agent Architecture provides the intelligence layer of the Medical Regulatory AI Platform.

By separating orchestration (LangGraph), decision-making (AI Agents), execution (Microservices), and infrastructure (Azure), the platform achieves a scalable, maintainable, and trustworthy architecture for AI-assisted medical and regulatory writing.

This document establishes the conceptual foundation for the remaining Agent Architecture documents, which will describe workflow orchestration, state management, tools, human review, prompt governance, and agent evaluation in detail.