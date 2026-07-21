# Epic 1 -- Milestone 1C

# Acceptance Test Plan -- RC1

**Project:** Medical Regulatory AI Platform\
**Epic:** Evidence Acquisition Foundation\
**Milestone:** 1C -- Document Registry & Lifecycle Management

------------------------------------------------------------------------

# 1. Purpose

This Acceptance Test Plan (ATP) defines the functional, technical, and
integration tests required to verify that Milestone 1C complies with the
approved RC1 architecture (FRS, TDS, DDS, and Architecture Review).

------------------------------------------------------------------------

# 2. Test Objectives

-   Verify document registration.
-   Verify template registration and association.
-   Verify immutable document versioning.
-   Verify lifecycle state transitions.
-   Verify metadata validation.
-   Verify auditability and soft delete.
-   Confirm backward compatibility with Milestones 1A and 1B.

------------------------------------------------------------------------

# 3. Test Environment

-   Python 3.12+
-   FastAPI
-   PostgreSQL
-   Async SQLAlchemy
-   Alembic
-   Pytest
-   Existing Milestone 1A & 1B database

------------------------------------------------------------------------

# 4. Functional Acceptance Tests

  -----------------------------------------------------------------------
  Test ID          Requirement             Expected Result
  ---------------- ----------------------- ------------------------------
  AT-001           Register document       Document created with UUID

  AT-002           Register template       Template stored successfully

  AT-003           Link document to active Exactly one active template
                   template                assigned

  AT-004           Upload document version Immutable version created

  AT-005           Current version update  Only one version marked
                                           current

  AT-006           Duplicate checksum      Upload rejected

  AT-007           Metadata validation     Invalid lookup values rejected

  AT-008           Lifecycle transition    Valid forward transitions
                                           succeed

  AT-009           Invalid lifecycle       Invalid transition rejected

  AT-010           Soft delete             Record hidden from default
                                           queries

  AT-011           Include deleted query   Deleted records returned only
                                           when requested

  AT-012           Audit fields            Created/Updated metadata
                                           populated
  -----------------------------------------------------------------------

------------------------------------------------------------------------

# 5. API Tests

## Documents

-   POST /documents
-   GET /documents
-   GET /documents/{id}
-   PUT /documents/{id}
-   DELETE /documents/{id}

## Versions

-   POST /documents/{id}/versions
-   GET /documents/{id}/versions

## Templates

-   CRUD operations

## Template Sections

-   CRUD operations

Expected: - Correct HTTP status codes - Valid response schema - Error
messages for invalid requests

------------------------------------------------------------------------

# 6. Database Validation

Verify:

-   Foreign keys
-   template_id relationship
-   Unique SHA-256 checksum
-   Single current version
-   Referential integrity
-   Seeded templates
-   Index creation

------------------------------------------------------------------------

# 7. Repository Tests

-   Soft-delete filtering
-   include_deleted=True support
-   CRUD operations
-   Pagination
-   Relationship loading

------------------------------------------------------------------------

# 8. Service Tests

Verify:

-   Business rule enforcement
-   Duplicate detection
-   Lifecycle validation
-   Template validation
-   Version coordination
-   Metadata validation

------------------------------------------------------------------------

# 9. Integration Tests

Workflow:

Upload → Register Document → Associate Template → Validate Metadata →
Create Version → Update Lifecycle → Persist Successfully

Expected: End-to-end transaction succeeds without architectural
violations.

------------------------------------------------------------------------

# 10. Regression Tests

Confirm:

-   Milestone 1A unchanged
-   Milestone 1B lookup entities unchanged
-   Existing APIs continue to work
-   Existing migrations remain valid

------------------------------------------------------------------------

# 11. Exit Criteria

Milestone 1C is accepted when:

-   All acceptance tests pass.
-   No critical defects remain.
-   RC1 architecture is fully implemented.
-   Backward compatibility is confirmed.
-   Code review completed.
-   Unit and integration tests pass.

------------------------------------------------------------------------

# 12. Deliverables

-   Test execution report
-   API validation report
-   Migration validation report
-   Coverage summary
-   Defect log (if any)
-   Final acceptance sign-off

------------------------------------------------------------------------

# Conclusion

Successful completion of this Acceptance Test Plan constitutes formal
acceptance of Milestone 1C and authorizes progression to Milestone 1D.
