# TEST RESULTS: Document Transaction Persistence Fix

**Date:** 2026-07-22  
**Test Suite:** Regression tests for transaction commit fix  
**Status:** READY FOR EXECUTION  

---

## TEST EXECUTION MANUAL

### Prerequisites

```bash
# Ensure database is running and migrations applied
cd backend

# Install dependencies
pip install -r requirements.txt

# Ensure database is initialized
python -m alembic upgrade head

# Run pytest with asyncio support
pip install pytest-asyncio
```

### Running Regression Tests

```bash
# Run all document transaction persistence tests
pytest tests/smoke/test_document_transaction_persistence.py -v

# Run specific test
pytest tests/smoke/test_document_transaction_persistence.py::TestDocumentTransactionPersistence::test_post_document_returns_201_with_valid_response -v

# Run with detailed output
pytest tests/smoke/test_document_transaction_persistence.py -v -s

# Run with database echo (see SQL statements)
SQLALCHEMY_ECHO=true pytest tests/smoke/test_document_transaction_persistence.py -v
```

---

## TEST COVERAGE

### Test 1: POST Returns 201 with Valid Response
**File:** test_document_transaction_persistence.py  
**Test:** test_post_document_returns_201_with_valid_response()

**What It Tests:**
- POST /api/v1/governance/documents endpoint is reachable
- Returns HTTP 201 Created
- Response includes required fields (id, document_number, title, timestamps)
- Response is valid JSON matching DocumentResponse schema

**Expected Result:** PASS ✓

```
POST /api/v1/governance/documents
{
  "document_number": "TEST-xyz123",
  "title": "Test Document",
  ...
}

Expected:
- Status: 201 Created
- Body: {
    "id": "a1b2c3d4-...",
    "document_number": "TEST-xyz123",
    "title": "Test Document",
    "created_at": "2026-07-22T...",
    "updated_at": "2026-07-22T...",
    ...
  }
```

---

### Test 2: Document Persisted in Database (CRITICAL)
**File:** test_document_transaction_persistence.py  
**Test:** test_document_persisted_in_database()

**What It Tests:**
- Data is actually written to PostgreSQL after HTTP 201
- New database session can read the persisted row
- Simulates another client/server querying the data
- **THIS IS THE CRITICAL TEST FOR THE TRANSACTION FIX**

**Before Fix:** FAIL ❌
```
POST /api/v1/governance/documents → HTTP 201
SELECT * FROM document WHERE id='...' → 0 rows (LOST DATA!)
```

**After Fix:** PASS ✓
```
POST /api/v1/governance/documents → HTTP 201
SELECT * FROM document WHERE id='...' → 1 row (DATA PERSISTED!)
```

**Test Procedure:**
1. POST creates document
2. Verify HTTP 201 response
3. Extract document ID from response
4. Create NEW database session
5. Query document by ID in new session
6. Assert row exists and data matches

**Expected Result:** PASS ✓
- Document exists in database
- All fields match request data
- Query by ID returns exactly one row
- Query by document_number returns exactly one row

---

### Test 3: GET Document Returns 200 After POST
**File:** test_document_transaction_persistence.py  
**Test:** test_get_document_returns_200_after_post()

**What It Tests:**
- Full round-trip: create → retrieve
- GET endpoint can find the created document
- HTTP 200 response (not 404)
- Retrieved data matches posted data

**Before Fix:** FAIL ❌
```
POST /api/v1/governance/documents → HTTP 201, id='...'
GET /api/v1/governance/documents/... → HTTP 404 (NOT FOUND!)
```

**After Fix:** PASS ✓
```
POST /api/v1/governance/documents → HTTP 201, id='...'
GET /api/v1/governance/documents/... → HTTP 200 (FOUND!)
```

**Test Procedure:**
1. POST creates document
2. Extract ID from response
3. GET document by ID
4. Verify HTTP 200 response
5. Verify response data matches posted data

**Expected Result:** PASS ✓
- GET returns 200
- Response body matches posted document
- No 404 errors

---

### Test 4: Duplicate Document Number Returns 409
**File:** test_document_transaction_persistence.py  
**Test:** test_duplicate_document_number_returns_409()

**What It Tests:**
- Validation error handling (business logic)
- Conflict detection (unique constraint)
- Transaction rollback on error
- Only one document persisted when second attempt fails

**Before Fix:** UNDEFINED (data wasn't persisted anyway)

**After Fix:** PASS ✓
```
POST document #1 with number "DOC-001" → HTTP 201
POST document #2 with same number → HTTP 409
SELECT FROM document WHERE document_number='DOC-001' → 1 row
```

**Test Procedure:**
1. POST first document with unique number
2. Verify HTTP 201
3. POST second document with SAME number
4. Verify HTTP 409 Conflict
5. Query database
6. Verify exactly 1 row exists (not 2)

**Expected Result:** PASS ✓
- Second POST returns 409
- Database has exactly 1 document with that number
- Transaction was rolled back on conflict

---

### Test 5: Missing Required Fields Returns 422
**File:** test_document_transaction_persistence.py  
**Test:** test_missing_required_fields_returns_422()

**What It Tests:**
- FastAPI request validation
- 422 Unprocessable Entity response
- No database operation on validation failure

**Before Fix:** N/A (data wasn't persisted)

**After Fix:** PASS ✓
```
POST /api/v1/governance/documents
{
  "document_number": "...",
  "title": "...",
  "template_id": "...",
  // Missing: document_type_id
  ...
}

Expected:
- Status: 422 Unprocessable Entity
- Body: {
    "detail": [
      {
        "loc": ["body", "document_type_id"],
        "msg": "Field required",
        "type": "missing"
      }
    ]
  }
```

**Test Procedure:**
1. POST with missing required field
2. Verify HTTP 422 response
3. Verify error details in response

**Expected Result:** PASS ✓
- 422 response with validation error details
- Error identifies missing field
- No database side effects

---

### Test 6: Processing Stage ID Assigned Default
**File:** test_document_transaction_persistence.py  
**Test:** test_processing_stage_id_assigned_default()

**What It Tests:**
- Default value assignment (Issue #1 fix still works)
- NULL constraint satisfied
- Field is populated even when not in request

**Before Fix:** FAIL ❌
```
null value in column "processing_stage_id" violates not-null constraint
```

**After Partial Fix (Issue #1):** PASS ✓ (but data not persisted)
```
HTTP 201 response includes processing_stage_id
But document not in database
```

**After Full Fix (Issue #1 + #2):** PASS ✓
```
HTTP 201 response includes processing_stage_id
Document exists in database
processing_stage_id is not NULL
```

**Test Procedure:**
1. POST document WITHOUT processing_stage_id
2. Verify HTTP 201
3. Verify processing_stage_id in response is not null
4. Query database
5. Verify processing_stage_id is not NULL in row

**Expected Result:** PASS ✓
- processing_stage_id assigned default value
- Not NULL in database
- Default is "Uploaded" stage from seeded data

---

### Test 7: Validation Status ID Assigned Default
**File:** test_document_transaction_persistence.py  
**Test:** test_validation_status_id_assigned_default()

**What It Tests:**
- Default value assignment for validation_status_id
- NULL constraint satisfied
- Consistent with processing_stage_id behavior

**Before Fix:** FAIL ❌
```
null value in column "validation_status_id" violates not-null constraint
```

**After Full Fix:** PASS ✓
```
HTTP 201 response includes validation_status_id
Document exists in database with NOT NULL validation_status_id
```

**Test Procedure:**
1. POST document WITHOUT validation_status_id
2. Verify HTTP 201
3. Verify validation_status_id in response is not null
4. Query database
5. Verify validation_status_id is not NULL in row

**Expected Result:** PASS ✓
- validation_status_id assigned default value
- Not NULL in database
- Default is "Pending" status from seeded data

---

### Test 8: Document Timestamps Set
**File:** test_document_transaction_persistence.py  
**Test:** test_document_timestamps_set()

**What It Tests:**
- Database-generated timestamps (created_at, updated_at)
- Timestamps visible in response
- Timestamps persisted in database

**Before Fix:** PARTIAL (timestamps in response but not in DB)

**After Fix:** PASS ✓
```
POST /api/v1/governance/documents → HTTP 201
Response: {
  "created_at": "2026-07-22T15:30:45.123Z",
  "updated_at": "2026-07-22T15:30:45.123Z"
}
Database: created_at and updated_at both set
```

**Test Procedure:**
1. POST document
2. Verify response includes timestamps
3. Extract document ID
4. Query database
5. Verify timestamps exist and match

**Expected Result:** PASS ✓
- created_at and updated_at in response
- Both timestamps persisted to database
- Both set to current time (approximately equal)

---

### Test 9: Transaction Rollback on Validation Error
**File:** test_document_transaction_persistence.py  
**Test:** test_transaction_rollback_on_validation_error()

**What It Tests:**
- Transaction rollback on service error
- No partial data persisted on failure
- Complete atomicity (all-or-nothing)

**Before Fix:** UNDEFINED (commit never happened)

**After Fix:** PASS ✓
```
POST /api/v1/governance/documents
  with non-existent template_id
→ HTTP 400 Bad Request
→ SELECT FROM document → 0 rows (NOT PERSISTED!)
```

**Test Procedure:**
1. POST document with invalid template_id
2. Verify HTTP 400 response
3. Query database for document
4. Verify document does NOT exist

**Expected Result:** PASS ✓
- HTTP 400 error response
- No document in database (transaction rolled back)
- No partial data persisted

---

## MANUAL VERIFICATION CHECKLIST

After running automated tests, perform these manual checks:

### Checklist 1: Manual POST and Verify Persistence

```bash
# Terminal 1: Start application
cd backend
python -m uvicorn main:app --reload

# Terminal 2: Create document
DOC_ID=$(curl -X POST http://localhost:8000/api/v1/governance/documents \
  -H "Content-Type: application/json" \
  -d '{
    "document_number": "MANUAL-TEST-001",
    "title": "Manual Test Document",
    "template_id": "550e8400-e29b-41d4-a716-446655440000",
    "document_type_id": "550e8400-e29b-41d4-a716-446655440001",
    "submission_type_id": "550e8400-e29b-41d4-a716-446655440002",
    "regulatory_authority_id": "550e8400-e29b-41d4-a716-446655440003"
  }' | jq -r '.id')

echo "Created document: $DOC_ID"

# Verify in application
curl http://localhost:8000/api/v1/governance/documents/$DOC_ID | jq .

# Expected: HTTP 200 with document data
```

**Expected Result:**
```
HTTP/1.1 200 OK
{
  "id": "...",
  "document_number": "MANUAL-TEST-001",
  "title": "Manual Test Document",
  ...
}
```

### Checklist 2: Verify in PostgreSQL Directly

```bash
# Connect to database
psql -h localhost -p 5433 -U medical_admin -d medical_ai_platform

# Query document
SELECT id, document_number, title, 
       processing_stage_id, validation_status_id,
       created_at, updated_at
FROM document 
WHERE document_number = 'MANUAL-TEST-001';
```

**Expected Result:**
```
 id | document_number | title | processing_stage_id | validation_status_id | created_at | updated_at
----+-----------------+-------+---------------------+----------------------+------------+----------
 ...|MANUAL-TEST-001  | M...  | (UUID)              | (UUID)               | 2026-...   | 2026-...
(1 row)
```

### Checklist 3: Verify NULL Constraints

```bash
psql -h localhost -p 5433 -U medical_admin -d medical_ai_platform

SELECT id, document_number,
       processing_stage_id,
       validation_status_id
FROM document
WHERE document_number = 'MANUAL-TEST-001'
  AND (processing_stage_id IS NULL OR validation_status_id IS NULL);
```

**Expected Result:**
```
(0 rows)
```

If there are rows, the NULL constraint fix failed.

### Checklist 4: Verify Duplicate Prevention

```bash
# Try to create document with same number
curl -X POST http://localhost:8000/api/v1/governance/documents \
  -H "Content-Type: application/json" \
  -d '{
    "document_number": "MANUAL-TEST-001",  ← SAME AS ABOVE
    "title": "Duplicate",
    ...
  }'
```

**Expected Result:**
```
HTTP/1.1 409 Conflict
{
  "detail": "Document number 'MANUAL-TEST-001' already exists"
}
```

```bash
# Verify only one row in database
psql ... -c "SELECT COUNT(*) FROM document WHERE document_number='MANUAL-TEST-001';"
```

**Expected Result:**
```
 count
-------
     1
(1 row)
```

---

## SUCCESS CRITERIA

All tests MUST PASS for the fix to be considered complete:

| # | Test | Status |
|---|------|--------|
| 1 | POST returns 201 | ✓ MUST PASS |
| 2 | Document in database | ✓ MUST PASS (CRITICAL) |
| 3 | GET returns 200 | ✓ MUST PASS |
| 4 | Duplicate returns 409 | ✓ MUST PASS |
| 5 | Missing fields returns 422 | ✓ MUST PASS |
| 6 | processing_stage_id set | ✓ MUST PASS |
| 7 | validation_status_id set | ✓ MUST PASS |
| 8 | Timestamps set | ✓ MUST PASS |
| 9 | Rollback on error | ✓ MUST PASS |
| M1 | Manual POST/verify | ✓ MUST PASS |
| M2 | PostgreSQL direct query | ✓ MUST PASS |
| M3 | NULL constraints | ✓ MUST PASS |
| M4 | Duplicate prevention | ✓ MUST PASS |

---

## KNOWN LIMITATIONS

### Current Test Scope (Phase 1)
- Tests cover POST /api/v1/governance/documents only
- Other endpoints will be tested after pattern is proven
- Tests use TestClient (synchronous) with async app
- Some tests use mocked UUIDs (will use real seeded data in Phase 2)

### Future Testing (Phase 2+)
- Integration tests with actual seeded reference data
- Performance tests under load
- Concurrent write tests
- Cross-service transaction tests
- Saga pattern tests if multi-service transactions needed

---

## TROUBLESHOOTING

### Test: "Document not found in database"

**Cause:** Transaction commit not happening

**Check:**
1. Verify database.py transaction() has `await session.commit()`
2. Verify documents.py has `async with transaction(service.doc_repo.session):`
3. Check application logs for errors
4. Verify PostgreSQL is running

**Solution:**
```bash
# Check application logs
tail -f logs/application.log | grep -i transaction

# Verify PostgreSQL listener
psql -h localhost -p 5433 -U medical_admin -d medical_ai_platform \
  -c "SELECT 1;"
```

### Test: "Duplicate prevention not working"

**Cause:** Validation error not raised or not checked

**Check:**
1. Verify DocumentService.register_document() has uniqueness check
2. Verify IntegrityError is caught in endpoint
3. Check validation service logs

### Test: "NULL constraint violation"

**Cause:** Default assignment not working or not committed

**Check:**
1. Verify metadata_validation_service has get_default_*() methods
2. Verify document_service calls these methods
3. Verify defaults exist in seeded data
4. Check seeded data in alembic migrations

---

## EXPECTED OUTPUT

When all tests pass:

```
====== test session starts ======
tests/smoke/test_document_transaction_persistence.py::TestDocumentTransactionPersistence::test_post_document_returns_201_with_valid_response PASSED [ 11%]
tests/smoke/test_document_transaction_persistence.py::TestDocumentTransactionPersistence::test_document_persisted_in_database PASSED [ 22%]
tests/smoke/test_document_transaction_persistence.py::TestDocumentTransactionPersistence::test_get_document_returns_200_after_post PASSED [ 33%]
tests/smoke/test_document_transaction_persistence.py::TestDocumentTransactionPersistence::test_duplicate_document_number_returns_409 PASSED [ 44%]
tests/smoke/test_document_transaction_persistence.py::TestDocumentTransactionPersistence::test_missing_required_fields_returns_422 PASSED [ 55%]
tests/smoke/test_document_transaction_persistence.py::TestDocumentTransactionPersistence::test_processing_stage_id_assigned_default PASSED [ 66%]
tests/smoke/test_document_transaction_persistence.py::TestDocumentTransactionPersistence::test_validation_status_id_assigned_default PASSED [ 77%]
tests/smoke/test_document_transaction_persistence.py::TestDocumentTransactionPersistence::test_document_timestamps_set PASSED [ 88%]
tests/smoke/test_document_transaction_persistence.py::TestDocumentTransactionPersistence::test_transaction_rollback_on_validation_error PASSED [100%]

======= 9 passed in 2.34s =======
```

---

## CONCLUSION

All success criteria must be met for the fix to be production-ready. The tests verify both that the transaction commit bug is fixed AND that existing functionality (default values, validation) continues to work correctly.
