# Medical Regulatory AI Platform

# 05 – Human-in-the-Loop (HITL)

**Document ID:** AA-005

**Version:** 1.0

**Status:** Draft

**Owner:** Lily Sinha

---

# 1. Purpose

This document defines the Human-in-the-Loop (HITL) architecture for the Medical Regulatory AI Platform.

The platform is designed to accelerate medical and regulatory writing through AI assistance while ensuring that all regulated content is reviewed and approved by qualified human experts before publication.

Human reviewers remain accountable for final decisions.

---

# 2. Why Human-in-the-Loop?

Medical and regulatory documents directly impact patient safety, clinical trials, and regulatory submissions.

Although AI can assist with drafting, summarization, and validation, it must not independently publish regulated content.

Human review is required to:

- Verify clinical accuracy
- Confirm scientific interpretation
- Validate citations
- Approve regulatory language
- Ensure organizational compliance
- Accept or reject AI recommendations

---

# 3. HITL Design Principles

The platform follows these principles:

- AI assists, humans decide.
- Human approval is mandatory for regulated outputs.
- Every decision is auditable.
- AI suggestions are explainable.
- Review history is preserved.
- Multiple reviewers may participate.
- Approval workflows are configurable.

---

# 4. High-Level HITL Workflow

```
AI Draft Generated
        │
        ▼
Quality Validation
        │
        ▼
Assign Reviewer
        │
        ▼
Reviewer Evaluation
        │
        ├───────────────┐
        │               │
     Approved        Revision Required
        │               │
        ▼               ▼
 Governance      Return to Authoring
        │
        ▼
Enterprise Publication
```

---

# 5. Reviewer Roles

The platform supports multiple reviewer roles.

| Role | Responsibility |
|------|----------------|
| Medical Writer | Draft generation and revision |
| Medical Reviewer | Clinical accuracy review |
| Safety Reviewer | Safety narrative review |
| QC Reviewer | Validation and quality checks |
| Regulatory Reviewer | Regulatory compliance review |
| Project Manager | Workflow coordination |
| Administrator | Workflow configuration and oversight |

Role-based permissions are enforced through Microsoft Entra ID (Azure AD).

---

# 6. Approval Workflow

The standard approval workflow is:

```
Draft Generated
      │
      ▼
Medical Review
      │
      ▼
Quality Review
      │
      ▼
Regulatory Review
      │
      ▼
Final Approval
      │
      ▼
Publication
```

Organizations may configure additional review stages as required.

---

# 7. Human Approval States

Each workflow moves through defined approval states.

```
Draft Created
      │
      ▼
Pending Review
      │
      ▼
In Review
      │
      ├──────────────┐
      │              │
 Approved        Rejected
      │              │
      ▼              ▼
Published     Revision Required
```

All state transitions are recorded in the workflow audit history.

---

# 8. Reviewer Actions

Reviewers can perform the following actions:

- Approve document
- Reject document
- Request revisions
- Add comments
- Suggest edits
- Highlight unsupported statements
- Validate citations
- Assign another reviewer
- Escalate issues

Each action updates the shared workflow state.

---

# 9. Review Comments

Comments are stored as structured records.

Each comment contains:

- Reviewer ID
- Section reference
- Comment type
- Severity
- Suggested resolution
- Timestamp
- Status

Comments remain linked to document versions.

---

# 10. Multi-Stage Review

Some documents require multiple approval stages.

Example:

```
Medical Review

↓

Quality Review

↓

Safety Review

↓

Regulatory Review

↓

Final Approval
```

LangGraph routes the workflow to the appropriate reviewer at each stage.

---

# 11. Parallel Reviews

Independent reviews may execute simultaneously.

Example:

```
Generated Draft
      │
      ▼
-------------------------
│                       │
▼                       ▼
Quality Review    Safety Review
│                       │
-------------------------
        │
        ▼
Regulatory Review
```

Parallel review reduces overall turnaround time.

---

# 12. Revision Workflow

If revisions are requested:

```
Reviewer

↓

Revision Requested

↓

Authoring Agent

↓

Updated Draft

↓

Quality Validation

↓

Reviewer
```

The workflow continues until approval is achieved.

---

# 13. Human Approval Checkpoints

LangGraph pauses execution at mandatory checkpoints.

Examples:

- CSR completion
- Clinical protocol draft
- Statistical summary
- Safety narrative
- Submission package

Execution resumes only after reviewer action.

---

# 14. LangGraph Pause and Resume

```
Authoring Complete

↓

Pause Workflow

↓

Await Reviewer Decision

↓

Resume Workflow

↓

Governance

↓

Integration
```

Workflow state remains persistent during the pause.

---

# 15. Reviewer Assignment

Reviewer assignment may be:

- Manual
- Role-based
- Project-based
- Department-based
- Rule-based

Assignments are managed by the Reviewer Workflow Platform.

---

# 16. Escalation Rules

Escalation occurs when:

- Review deadline is exceeded
- Reviewer rejects multiple revisions
- Compliance issue is detected
- Workflow remains inactive

Escalated workflows are reassigned or flagged for project managers.

---

# 17. Audit Trail

Every reviewer action is logged.

Audit entries include:

- Reviewer identity
- Timestamp
- Action performed
- Previous state
- New state
- Comments
- Document version

Audit records are immutable.

---

# 18. Electronic Signatures

Where required, approvals support electronic signatures.

Captured information includes:

- Reviewer identity
- Date and time
- Document version
- Approval decision
- Authentication details

Electronic signatures support regulatory compliance requirements (e.g., 21 CFR Part 11).

---

# 19. Notifications

The platform notifies reviewers when:

- Review is assigned
- Revision is requested
- Deadline approaches
- Approval is completed
- Escalation occurs

Notifications may be delivered through:

- Microsoft Teams
- Email
- In-application alerts

---

# 20. Security

Reviewer actions are protected by:

- Microsoft Entra ID authentication
- Role-Based Access Control (RBAC)
- Project-level authorization
- Audit logging
- Encrypted communication (TLS)

Sensitive workflow data is encrypted at rest.

---

# 21. Integration with Workflow State

The shared workflow state stores:

- Current reviewer
- Review status
- Review history
- Comments
- Approval decision
- Approval timestamps
- Escalation status

Agents use this information to determine the next workflow step.

---

# 22. Integration with Platform Epics

| Epic | HITL Responsibility |
|------|---------------------|
| AI Authoring Platform | Generate drafts for review |
| Quality Assurance Platform | Validate drafts before review |
| Safety Narrative Platform | Route safety documents |
| Reviewer Workflow Platform | Manage reviewers and approvals |
| AI Governance Platform | Record approval and compliance |
| Enterprise Integration Platform | Publish only approved documents |

---

# 23. Mermaid Workflow Diagram

```mermaid
flowchart TD

A[Draft Generated]
--> B[Quality Validation]

B --> C[Assign Reviewer]

C --> D[Medical Review]

D --> E{Decision}

E -->|Approve| F[Governance Review]

E -->|Revision Required| G[Authoring Agent]

G --> B

F --> H[Enterprise Publication]
```

---

# 24. Best Practices

- Require human approval for regulated content.
- Preserve complete review history.
- Support multiple review stages.
- Enable structured comments.
- Pause workflows during review.
- Resume without losing state.
- Enforce role-based permissions.
- Maintain immutable audit logs.
- Support electronic signatures where required.

---

# 25. Future Enhancements

Future capabilities may include:

- AI-assisted review recommendations
- Reviewer workload balancing
- Intelligent reviewer assignment
- Automatic deadline prediction
- Risk-based review prioritization
- Collaborative real-time review
- Review analytics dashboards

---

# 26. Summary

The Human-in-the-Loop architecture ensures that AI-generated medical and regulatory content is reviewed, validated, and approved by qualified experts before publication.

By integrating structured review workflows with LangGraph, shared workflow state, reviewer management, and governance controls, the platform maintains regulatory compliance while significantly improving authoring efficiency.

Human expertise remains central to every regulated decision, with AI serving as an intelligent assistant rather than an autonomous decision-maker.