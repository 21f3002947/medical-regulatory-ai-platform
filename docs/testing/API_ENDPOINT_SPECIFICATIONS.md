# Complete API Endpoint Specifications
## Medical Regulatory AI Platform - Epic 1

**Document Version:** 1.0  
**Generated:** 2026-07-22  
**Status:** Complete Specification of All 23 Endpoints

---

## Quick Reference: Endpoint Summary

| Category | Count | Status |
|----------|-------|--------|
| Health & Documentation | 3 | ✅ Verified |
| Document CRUD | 7 | ✅ Registered |
| Document Versions | 3 | ✅ Registered |
| Templates CRUD | 5 | ✅ Registered |
| Template Sections | 5 | ✅ Registered |
| **TOTAL** | **23** | **✅ Complete** |

---

## 1. HEALTH & DOCUMENTATION ENDPOINTS

### 1.1 Health Check
**Endpoint:** `GET /health`

```json
REQUEST:
  GET /health

RESPONSE (200 OK):
{
  "status": "healthy"
}
```

### 1.2 Swagger Documentation
**Endpoint:** `GET /docs`
- Renders interactive Swagger UI
- All endpoints documented
- Request/response examples available

### 1.3 OpenAPI Schema
**Endpoint:** `GET /openapi.json`
- Complete OpenAPI 3.0 specification
- Machine-readable endpoint definitions
- Consumable by Swagger, ReDoc, code generators

---

## 2. DOCUMENT ENDPOINTS

### 2.1 Register Document
**Endpoint:** `POST /api/v1/governance/documents`  
**Status Code:** 201 Created

```python
REQUEST BODY:
{
    "document_number": "DOC-20260722-001",           # Required, unique, max 255 chars
    "title": "ICH E3 Clinical Safety Report",        # Required, max 512 chars
    "template_id": "550e8400-e29b-41d4-a716-...",   # Required, UUID
    "document_type_id": "550e8400-e29b-41d4-...",   # Required, UUID (1B lookup)
    "submission_type_id": "550e8400-e29b-41d4-...", # Required, UUID (1B lookup)
    "regulatory_authority_id": "550e8400-...",      # Required, UUID (1B lookup)
    "description": "Safety analysis..."              # Optional, max 5000 chars
}

RESPONSE (201 Created):
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "document_number": "DOC-20260722-001",
    "title": "ICH E3 Clinical Safety Report",
    "description": "Safety analysis...",
    "template_id": "550e8400-e29b-41d4-a716-...",
    "document_type_id": "550e8400-e29b-41d4-...",
    "submission_type_id": "550e8400-e29b-41d4-...",
    "regulatory_authority_id": "550e8400-...",
    "processing_stage_id": "550e8400-...",          # DRAFT stage
    "validation_status_id": "550e8400-...",
    "current_version_id": null,
    "created_by": "api_user",
    "updated_by": "api_user",
    "created_at": "2026-07-22T10:30:45.123Z",
    "updated_at": "2026-07-22T10:30:45.123Z",
    "is_deleted": false
}
```

**Error Cases:**
- `409 Conflict` - Duplicate document_number
- `400 Bad Request` - Invalid template_id or lookup IDs
- `422 Unprocessable Entity` - Validation error

---

### 2.2 List Documents
**Endpoint:** `GET /api/v1/governance/documents`  
**Status Code:** 200 OK

```python
QUERY PARAMETERS:
  skip: int = 0              # Number to skip (default: 0, min: 0)
  limit: int = 100           # Records per page (default: 100, min: 1, max: 1000)
  template_id: UUID | null   # Filter by template (optional)
  document_type_id: UUID | null  # Filter by type (optional)
  processing_stage_id: UUID | null  # Filter by stage (optional)

REQUEST:
  GET /api/v1/governance/documents?skip=0&limit=10

RESPONSE (200 OK):
{
    "items": [
        {
            "id": "...",
            "document_number": "DOC-20260722-001",
            "title": "ICH E3 Clinical Safety Report",
            "document_type_id": "...",
            "processing_stage_id": "...",
            "current_version_id": null,
            "created_at": "2026-07-22T10:30:45.123Z"
        }
    ],
    "total": 42,
    "skip": 0,
    "limit": 10,
    "has_more": true
}
```

---

### 2.3 Get Document by ID
**Endpoint:** `GET /api/v1/governance/documents/{document_id}`  
**Status Code:** 200 OK

```python
REQUEST:
  GET /api/v1/governance/documents/550e8400-e29b-41d4-a716-446655440000

RESPONSE (200 OK):
{
    # Full document object with all fields (see Register response)
}
```

**Error Cases:**
- `404 Not Found` - Document doesn't exist or is soft-deleted
- `422 Unprocessable Entity` - Invalid UUID format

---

### 2.4 Update Document (Not Implemented)
**Endpoint:** `PUT /api/v1/governance/documents/{document_id}`  
**Status Code:** 501 Not Implemented

```python
RESPONSE (501):
{
    "detail": "Update not yet implemented"
}
```

---

### 2.5 Delete Document (Soft Delete)
**Endpoint:** `DELETE /api/v1/governance/documents/{document_id}`  
**Status Code:** 204 No Content

```python
REQUEST:
  DELETE /api/v1/governance/documents/550e8400-e29b-41d4-a716-446655440000

RESPONSE (204):
# Empty body, all versions also soft-deleted
```

**Effect:**
- Sets `is_deleted = true` on document
- Cascades to all document versions
- Document excluded from list queries

---

### 2.6 Transition Document Lifecycle
**Endpoint:** `POST /api/v1/governance/documents/{document_id}/transition`  
**Status Code:** 200 OK

```python
REQUEST BODY:
{
    "new_stage_id": "550e8400-e29b-41d4-a716-..."  # Target processing stage (UUID)
}

RESPONSE (200 OK):
{
    # Full document object with updated processing_stage_id
}

VALID TRANSITIONS:
  DRAFT → REGISTERED
  REGISTERED → VALIDATING
  VALIDATING → PARSING
  PARSING → PROCESSING
  PROCESSING → COMPLETED or FAILED

INVALID:
  No backward transitions allowed
  No stage skipping allowed
  No loops allowed
```

**Error Cases:**
- `404 Not Found` - Document or stage doesn't exist
- `422 Unprocessable Entity` - Invalid state transition

---

### 2.7 Associate Template with Document
**Endpoint:** `POST /api/v1/governance/documents/{document_id}/template`  
**Status Code:** 200 OK

```python
REQUEST BODY:
{
    "template_id": "550e8400-e29b-41d4-a716-..."  # New template (UUID)
}

RESPONSE (200 OK):
{
    # Full document object with updated template_id
}
```

**Business Rules:**
- Template must be active (active_flag = true)
- Template must exist
- Updates document's template association

---

## 3. DOCUMENT VERSION ENDPOINTS

### 3.1 Upload New Version
**Endpoint:** `POST /api/v1/governance/documents/{document_id}/versions`  
**Status Code:** 201 Created

```python
REQUEST BODY:
{
    "original_filename": "report.pdf",              # Required, max 512 chars
    "storage_filename": "doc_550e8400_v1.pdf",     # Required, max 512 chars
    "blob_location": "s3://bucket/path/file.pdf",  # Required, max 1024 chars
    "mime_type": "application/pdf",                # Required, must contain /
    "file_size": 2048576,                          # Required, > 0
    "sha256_checksum": "e3b0c44298fc1c14..."      # Required, 64 hex chars
}

RESPONSE (201 Created):
{
    "id": "550e8400-e29b-41d4-a716-...",
    "document_id": "550e8400-e29b-41d4-a716-...",
    "version_number": 1,
    "original_filename": "report.pdf",
    "storage_filename": "doc_550e8400_v1.pdf",
    "blob_location": "s3://bucket/path/file.pdf",
    "mime_type": "application/pdf",
    "file_size": 2048576,
    "sha256_checksum": "e3b0c44298fc1c14...",
    "uploaded_by": "api_user",
    "uploaded_at": "2026-07-22T10:35:45.123Z",
    "is_current_version": true
}

BUSINESS RULES:
  - SHA-256 checksum must be globally unique (no duplicates)
  - Version numbers auto-incremented (1, 2, 3, ...)
  - First version automatically becomes current
  - Previous current version remains in history
  - Immutable after creation
```

**Error Cases:**
- `404 Not Found` - Document doesn't exist
- `409 Conflict` - Duplicate SHA-256 checksum
- `422 Unprocessable Entity` - Invalid input

---

### 3.2 List Document Versions
**Endpoint:** `GET /api/v1/governance/documents/{document_id}/versions`  
**Status Code:** 200 OK

```python
QUERY PARAMETERS:
  skip: int = 0      # Default: 0
  limit: int = 100   # Default: 100, max: 1000

REQUEST:
  GET /api/v1/governance/documents/{id}/versions?skip=0&limit=10

RESPONSE (200 OK):
{
    "items": [
        {
            "id": "...",
            "version_number": 1,
            "original_filename": "report.pdf",
            "is_current_version": false,
            "mime_type": "application/pdf",
            "file_size": 2048576,
            "uploaded_at": "2026-07-22T10:35:45.123Z"
        },
        {
            "id": "...",
            "version_number": 2,
            "original_filename": "report_v2.pdf",
            "is_current_version": true,
            "mime_type": "application/pdf",
            "file_size": 2097152,
            "uploaded_at": "2026-07-22T10:40:45.123Z"
        }
    ],
    "total": 2,
    "skip": 0,
    "limit": 10,
    "has_more": false
}
```

---

### 3.3 Get Current Version
**Endpoint:** `GET /api/v1/governance/documents/{document_id}/versions/current`  
**Status Code:** 200 OK

```python
REQUEST:
  GET /api/v1/governance/documents/{id}/versions/current

RESPONSE (200 OK):
{
    "id": "550e8400-e29b-41d4-a716-...",
    "document_id": "550e8400-e29b-41d4-a716-...",
    "version_number": 2,
    "original_filename": "report_v2.pdf",
    "storage_filename": "doc_550e8400_v2.pdf",
    "blob_location": "s3://bucket/path/file_v2.pdf",
    "mime_type": "application/pdf",
    "file_size": 2097152,
    "sha256_checksum": "...",
    "uploaded_by": "api_user",
    "uploaded_at": "2026-07-22T10:40:45.123Z",
    "is_current_version": true
}
```

**Error Cases:**
- `404 Not Found` - Document doesn't exist or no versions uploaded

---

## 4. TEMPLATE ENDPOINTS

### 4.1 Register Template
**Endpoint:** `POST /api/v1/governance/templates`  
**Status Code:** 201 Created

```python
REQUEST BODY:
{
    "template_name": "ICH E3 Clinical Safety Report",  # Required, unique, max 512
    "template_version": "2.1",                          # Required, max 50
    "template_type_id": "550e8400-e29b-41d4-...",     # Required, UUID (1B)
    "regulatory_authority_id": "550e8400-...",         # Required, UUID (1B)
    "description": "Standard format for..."             # Optional, max 5000
}

RESPONSE (201 Created):
{
    "id": "550e8400-e29b-41d4-a716-...",
    "template_name": "ICH E3 Clinical Safety Report",
    "template_version": "2.1",
    "template_type_id": "550e8400-e29b-41d4-...",
    "regulatory_authority_id": "550e8400-...",
    "description": "Standard format for...",
    "active_flag": true,
    "created_at": "2026-07-22T10:45:45.123Z",
    "updated_at": "2026-07-22T10:45:45.123Z"
}
```

---

### 4.2 List Templates
**Endpoint:** `GET /api/v1/governance/templates`  
**Status Code:** 200 OK

```python
QUERY PARAMETERS:
  skip: int = 0      # Default: 0
  limit: int = 100   # Default: 100, max: 1000

RESPONSE (200 OK):
{
    "items": [
        {
            "id": "...",
            "template_name": "ICH E3 Clinical Safety Report",
            "template_version": "2.1",
            "active_flag": true,
            "template_type_id": "...",
            "regulatory_authority_id": "..."
        }
    ],
    "total": 15,
    "skip": 0,
    "limit": 100,
    "has_more": false
}
```

---

### 4.3 Get Template by ID
**Endpoint:** `GET /api/v1/governance/templates/{template_id}`  
**Status Code:** 200 OK

```python
RESPONSE (200 OK):
{
    # Full template object
}
```

---

### 4.4 Update Template
**Endpoint:** `PUT /api/v1/governance/templates/{template_id}`  
**Status Code:** 200 OK

```python
REQUEST BODY:
{
    "description": "Updated description..."  # Optional, max 5000
}

RESPONSE (200 OK):
{
    # Full template object with updated description
}

RESTRICTIONS:
  - Only description can be updated
  - template_name and template_version are immutable
  - active_flag updated via DELETE endpoint
```

---

### 4.5 Delete Template (Deactivate)
**Endpoint:** `DELETE /api/v1/governance/templates/{template_id}`  
**Status Code:** 204 No Content

```python
RESPONSE (204):
# Empty body

EFFECT:
  - Sets active_flag = false (soft deactivation, not hard delete)
  - Template retained for regulatory traceability
  - Cannot be used for new document associations
```

---

## 5. TEMPLATE SECTION ENDPOINTS

### 5.1 Create Section
**Endpoint:** `POST /api/v1/governance/templates/{template_id}/sections`  
**Status Code:** 201 Created

```python
REQUEST BODY:
{
    "section_number": "2.1.3",                          # Required, max 50
    "section_title": "Safety Summary",                  # Required, max 512
    "parent_section_id": "550e8400-e29b-41d4-...",    # Optional (null for root)
    "display_order": 3,                                 # Optional, default: 0
    "required_flag": true,                              # Optional, default: true
    "expected_evidence_type_id": "550e8400-..."        # Optional (future use)
}

RESPONSE (201 Created):
{
    "id": "550e8400-e29b-41d4-a716-...",
    "template_id": "550e8400-e29b-41d4-a716-...",
    "section_number": "2.1.3",
    "section_title": "Safety Summary",
    "parent_section_id": "550e8400-e29b-41d4-...",
    "display_order": 3,
    "required_flag": true,
    "expected_evidence_type_id": "550e8400-...",
    "active_flag": true,
    "created_at": "2026-07-22T11:00:45.123Z",
    "updated_at": "2026-07-22T11:00:45.123Z"
}

BUSINESS RULES:
  - Hierarchy max depth: 4 levels
  - section_number unique within template
  - Parent must belong to same template
  - Automatic depth validation
```

**Error Cases:**
- `404 Not Found` - Template doesn't exist
- `422 Unprocessable Entity` - Hierarchy depth exceeded or invalid parent
- `409 Conflict` - Duplicate section_number in template

---

### 5.2 List Sections
**Endpoint:** `GET /api/v1/governance/templates/{template_id}/sections`  
**Status Code:** 200 OK

```python
REQUEST:
  GET /api/v1/governance/templates/{template_id}/sections

RESPONSE (200 OK):
[
    {
        "id": "...",
        "section_number": "1",
        "section_title": "Introduction",
        "template_id": "...",
        "parent_section_id": null,
        "display_order": 0,
        "required_flag": true,
        "expected_evidence_type_id": null,
        "active_flag": true,
        "created_at": "...",
        "updated_at": "..."
    },
    {
        "id": "...",
        "section_number": "2",
        "section_title": "Clinical Summary",
        "template_id": "...",
        "parent_section_id": null,
        "display_order": 1,
        "required_flag": true,
        "expected_evidence_type_id": null,
        "active_flag": true,
        "created_at": "...",
        "updated_at": "..."
    },
    {
        "id": "...",
        "section_number": "2.1",
        "section_title": "Efficacy",
        "template_id": "...",
        "parent_section_id": "... (section 2)",
        "display_order": 0,
        "required_flag": true,
        "expected_evidence_type_id": null,
        "active_flag": true,
        "created_at": "...",
        "updated_at": "..."
    }
]

NOTE: Returns flat array (not tree structure)
```

---

### 5.3 Get Section by ID
**Endpoint:** `GET /api/v1/governance/template-sections/{section_id}`  
**Status Code:** 200 OK

```python
RESPONSE (200 OK):
{
    # Full section object
}
```

---

### 5.4 Update Section
**Endpoint:** `PUT /api/v1/governance/template-sections/{section_id}`  
**Status Code:** 200 OK

```python
REQUEST BODY:
{
    "section_title": "Updated Title",     # Optional
    "display_order": 5,                   # Optional
    "required_flag": false                # Optional
}

RESPONSE (200 OK):
{
    # Full section object with updated fields
}

IMMUTABLE FIELDS:
  - section_number (cannot change)
  - parent_section_id (cannot change)
  - template_id (cannot change)
```

---

### 5.5 Delete Section (Deactivate)
**Endpoint:** `DELETE /api/v1/governance/template-sections/{section_id}`  
**Status Code:** 204 No Content

```python
RESPONSE (204):
# Empty body

EFFECT:
  - Sets active_flag = false (soft deactivation)
  - Section retained for regulatory traceability
  - Cannot be used in new submissions
```

---

## APPENDIX: HTTP Status Codes Reference

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Successful GET/PUT operations |
| 201 | Created | Successful POST operations |
| 204 | No Content | Successful DELETE operations |
| 400 | Bad Request | Invalid business logic |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Unique constraint violation |
| 422 | Unprocessable Entity | Validation error or state violation |
| 500 | Internal Server Error | Server-side error |
| 501 | Not Implemented | Feature not yet implemented |

---

**Document Complete**  
All 23 endpoints fully specified with request/response formats, error cases, and business rules.
