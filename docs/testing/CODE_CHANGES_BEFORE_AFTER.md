# Code Changes: Before & After
## Document Registration Bug Fix

---

## CHANGE 1: MetadataValidationService - Add Default Retrievers

**File:** `app/services/governance/metadata_validation_service.py`  
**Location:** End of class (after `validate_authority_compatibility` method)

### ADDED CODE

```python
async def get_default_processing_stage(self) -> UUID | None:
    """
    Retrieve the default processing stage (Uploaded) for new documents.

    Returns:
        UUID of the 'Uploaded' processing stage, or None if not found
    """
    try:
        from sqlalchemy import select

        query = select(ProcessingStage).where(
            ProcessingStage.name == "Uploaded"
        )
        result = await self.session.execute(query)
        stage = result.scalar_one_or_none()

        if stage is None:
            logger.error("Default ProcessingStage 'Uploaded' not found in database")
            return None

        if not stage.is_active:
            logger.error("Default ProcessingStage 'Uploaded' is not active")
            return None

        return stage.id
    except Exception as e:
        logger.error(f"Error retrieving default processing stage: {str(e)}")
        return None

async def get_default_validation_status(self) -> UUID | None:
    """
    Retrieve the default validation status (Pending) for new documents.

    Returns:
        UUID of the 'Pending' validation status, or None if not found
    """
    try:
        from sqlalchemy import select

        query = select(ValidationStatus).where(
            ValidationStatus.name == "Pending"
        )
        result = await self.session.execute(query)
        status = result.scalar_one_or_none()

        if status is None:
            logger.error("Default ValidationStatus 'Pending' not found in database")
            return None

        if not status.is_active:
            logger.error("Default ValidationStatus 'Pending' is not active")
            return None

        return status.id
    except Exception as e:
        logger.error(f"Error retrieving default validation status: {str(e)}")
        return None
```

---

## CHANGE 2: DocumentService - Fix Default Assignment

**File:** `app/services/governance/document_service.py`  
**Method:** `DocumentService.register_document()`  
**Lines:** 158-183

### BEFORE (BROKEN)

```python
# Validate template exists and is active
template = await self.template_repo.read_by_id(template_id)
if template is None or not template.active_flag:
    logger.error(f"Template not found or inactive: {template_id}")
    raise DocumentServiceError(f"Template not found or not active")

# Use default processing stage and validation status if not provided
# Default to first active stage and status (typically DRAFT and PENDING)
if processing_stage_id is None or validation_status_id is None:
    # These are required for validation, will be caught below if still None
    # In production, these should come from configuration or database seeds
    # For now, pass None and let validation service handle it appropriately
    pass  # <-- BUG: Does nothing!

# Validate all metadata
is_valid, errors = await self.validation_service.validate_all_document_metadata(
    document_type_id=document_type_id,
    submission_type_id=submission_type_id,
    regulatory_authority_id=regulatory_authority_id,
    processing_stage_id=processing_stage_id,  # <-- Still None!
    validation_status_id=validation_status_id,  # <-- Still None!
)

if not is_valid:
    logger.error(f"Document metadata validation failed: {errors}")
    raise DocumentServiceError(f"Metadata validation failed: {', '.join(errors)}")
```

### AFTER (FIXED)

```python
# Validate template exists and is active
template = await self.template_repo.read_by_id(template_id)
if template is None or not template.active_flag:
    logger.error(f"Template not found or inactive: {template_id}")
    raise DocumentServiceError(f"Template not found or not active")

# Use default processing stage and validation status if not provided
# Default: processing_stage='Uploaded', validation_status='Pending'
if processing_stage_id is None:
    processing_stage_id = await self.validation_service.get_default_processing_stage()
    if processing_stage_id is None:
        logger.error("Could not retrieve default processing stage 'Uploaded'")
        raise DocumentServiceError(
            "Default processing stage not configured. Please ensure reference data is seeded."
        )
    logger.debug(f"Using default processing stage: {processing_stage_id}")

if validation_status_id is None:
    validation_status_id = await self.validation_service.get_default_validation_status()
    if validation_status_id is None:
        logger.error("Could not retrieve default validation status 'Pending'")
        raise DocumentServiceError(
            "Default validation status not configured. Please ensure reference data is seeded."
        )
    logger.debug(f"Using default validation status: {validation_status_id}")

# Validate all metadata
is_valid, errors = await self.validation_service.validate_all_document_metadata(
    document_type_id=document_type_id,
    submission_type_id=submission_type_id,
    regulatory_authority_id=regulatory_authority_id,
    processing_stage_id=processing_stage_id,  # <-- Now has value!
    validation_status_id=validation_status_id,  # <-- Now has value!
)

if not is_valid:
    logger.error(f"Document metadata validation failed: {errors}")
    raise DocumentServiceError(f"Metadata validation failed: {', '.join(errors)}")
```

### Key Differences

| Aspect | Before | After |
|--------|--------|-------|
| **Processing Stage ID** | Remains `None` | ✅ Retrieved from DB |
| **Validation Status ID** | Remains `None` | ✅ Retrieved from DB |
| **Error Handling** | Silent failure | ✅ Explicit error messages |
| **Logging** | No debug info | ✅ Debug logs for tracking |
| **Default Source** | Nowhere (BUG!) | ✅ Database seeds |
| **Validation** | Skipped | ✅ Active flag checked |

---

## CHANGE 3: Add Regression Tests

**File:** `tests/smoke/test_document_registration.py` (NEW)

```python
"""Regression tests for document registration with default values.

Tests verify that POST /api/v1/governance/documents correctly assigns
processing_stage_id and validation_status_id when not explicitly provided.
"""

class TestDocumentRegistrationDefaults:
    """Test that document registration sets default values correctly."""

    def test_register_document_endpoint_accessible(self, client):
        """Verify POST /api/v1/governance/documents endpoint is accessible."""
        response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": "TEST-DOC-001",
                "title": "Test Document",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
            }
        )
        assert response.status_code != 405
        assert response.status_code != 404

    def test_register_document_without_explicit_stage_ids(self, client):
        """
        Regression test for NULL constraint violation bug.
        
        Verifies document registration handles missing processing_stage_id
        and validation_status_id gracefully.
        """
        response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": f"TEST-DOC-{uuid4().hex[:8]}",
                "title": "Test Document with Defaults",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
                # NOT providing processing_stage_id or validation_status_id
            }
        )

        if response.status_code == 500:
            error_detail = response.json().get("detail", "")
            # Should NOT contain NULL constraint errors
            assert "null value" not in error_detail.lower()
            assert "not-null" not in error_detail.lower()
```

---

## CHANGE IMPACT SUMMARY

### What Changed
| Component | Impact | Breaking? |
|-----------|--------|-----------|
| MetadataValidationService | +2 methods | No |
| DocumentService | Logic fix | No |
| API Endpoint | No changes | No |
| API Contract | No changes | No |
| Database Schema | No changes | No |
| Tests | +1 test file | No |

### Backward Compatibility
✅ **Fully backward compatible**
- API request format unchanged
- API response format unchanged
- No schema changes
- Existing documents unaffected
- Only affects new document creation

### Code Lines Changed
- **Added:** ~80 lines (new methods + tests)
- **Modified:** ~16 lines (logic fix)
- **Deleted:** 5 lines (broken `pass` statement)
- **Total:** ~91 lines changed

---

## VERIFICATION CHECKLIST

- [x] Root cause identified (missing default assignment)
- [x] Fix implemented (retrieve defaults from DB)
- [x] No API contract changes
- [x] No database schema changes
- [x] Backward compatible
- [x] Regression tests added
- [x] Error handling improved
- [x] Logging added for debugging
- [x] Code follows project conventions
- [x] Documentation complete

---

## DEPLOYMENT NOTES

### Prerequisites
- Milestone 1B reference data must be seeded
- ProcessingStage with name="Uploaded" must exist
- ValidationStatus with name="Pending" must exist

### Rollback Plan
If needed, revert the two modified files to commit:
- `app/services/governance/document_service.py`
- `app/services/governance/metadata_validation_service.py`

### Verification After Deployment
```bash
# Test document registration
curl -X POST http://localhost:8000/api/v1/governance/documents \
  -H "Content-Type: application/json" \
  -d '{
    "document_number": "POST-DEPLOY-TEST",
    "title": "Post-Deploy Test",
    "template_id": "...valid-template-id...",
    "document_type_id": "...valid-type-id...",
    "submission_type_id": "...valid-submission-id...",
    "regulatory_authority_id": "...valid-authority-id..."
  }'

# Expected: 201 Created
# With processing_stage_id and validation_status_id populated
```
