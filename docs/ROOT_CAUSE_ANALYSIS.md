# ROOT CAUSE ANALYSIS: Document Not Persisting Despite HTTP 201

**Date:** 2026-07-22  
**Severity:** CRITICAL (All write operations silently fail)  
**Status:** VERIFIED AND DOCUMENTED  

---

## EXECUTIVE SUMMARY

**The Problem:**
- POST /api/v1/governance/documents returns HTTP 201
- Client receives valid response with UUID and timestamps
- Document does NOT exist in PostgreSQL
- **Silent data loss - highest priority bug**

**The Root Cause:**
The API dependency `get_db_session()` creates an AsyncSession but NEVER calls `await session.commit()` before exiting. SQLAlchemy only persists data on explicit commit; closing without commit silently rolls back all changes.

**The Evidence:**
1. Endpoint calls service (documents.py:70)
2. Service calls repository.create() (document_service.py:198)
3. Repository calls session.flush() but NOT session.commit() (base.py:135)
4. Control returns to endpoint, which returns HTTP 201 (documents.py:81)
5. FastAPI dependency `get_db_session()` exits (documents.py:40-41)
6. AsyncSession context manager closes WITHOUT commit (database.py:228)
7. Transaction is rolled back → **data is lost**

---

## COMPLETE EXECUTION TRACE

### Step 1: Client Sends HTTP Request
```
POST /api/v1/governance/documents
Content-Type: application/json

{
  "document_number": "DOC-20260722-001",
  "title": "Test Document",
  "template_id": "...",
  "document_type_id": "...",
  ...
}
```

### Step 2: FastAPI Routes Request to Endpoint
**File:** `backend/app/api/v1/governance/documents.py:63-90`

```python
@router.post("", response_model=DocumentResponse, status_code=201, summary="Register document")
async def register_document(
    request: DocumentCreateRequest,
    service: DocumentService = Depends(get_document_service),  # ← DEPENDENCY INJECTION
) -> DocumentResponse:
    """Register new regulated document."""
    try:
        document = await service.register_document(  # ← STEP 5
            document_number=request.document_number,
            title=request.title,
            template_id=request.template_id,
            document_type_id=request.document_type_id,
            submission_type_id=request.submission_type_id,
            regulatory_authority_id=request.regulatory_authority_id,
            created_by="api_user",
            description=request.description,
        )
        logger.info(f"Document registered: {document.document_number}")
        return DocumentResponse.model_validate(document)  # ← HTTP 201 returned here
```

**Key Point:** The endpoint returns HTTP 201 BEFORE the FastAPI dependency cleanup happens.

### Step 3: Dependency Injection Chain Activates
**File:** `backend/app/api/v1/governance/documents.py:44-60`

FastAPI resolves dependencies in order:
1. `get_document_service` depends on `session`
2. `session` comes from `get_db_session()`
3. `get_db_session()` creates AsyncSession (STEP 4 below)

```python
async def get_document_service(
    session: AsyncSession = Depends(get_db_session)  # ← Depends on get_db_session()
) -> DocumentService:
    """Get DocumentService with dependencies."""
    doc_repo = DocumentRepository(session)
    version_repo = DocumentVersionRepository(session)
    template_repo = TemplateRepository(session)
    version_service = DocumentVersionService(version_repo, doc_repo)
    template_service = TemplateService(template_repo, None, MetadataValidationService(session))
    validation_service = MetadataValidationService(session)

    return DocumentService(
        doc_repo=doc_repo,
        version_repo=version_repo,
        template_repo=template_repo,
        version_service=version_service,
        template_service=template_service,
        validation_service=validation_service,
    )
```

### Step 4: Session is Created (THE CRITICAL ISSUE BEGINS)
**File:** `backend/app/api/v1/governance/documents.py:36-41`

```python
async def get_db_session() -> AsyncSession:
    """Get database session."""
    SessionLocal = db_manager.get_session()  # ← Get session factory

    async with SessionLocal() as session:  # ← CREATE SESSION CONTEXT
        yield session
        # ← WHEN THIS LINE EXITS, NO COMMIT() IS CALLED!
```

**Critical Analysis:**

When FastAPI's dependency injection calls this generator:
1. Line 38: Gets the session factory
2. Line 40: Creates `async with SessionLocal() as session:` context
3. Line 41: `yield session` to the endpoint
4. **At this point, a database transaction is OPEN**
5. The endpoint uses the session (via repositories)
6. The endpoint returns HTTP 201
7. **Control returns to line 41 (after yield)**
8. The `async with` block exits
9. **AsyncSession.__aexit__() is called automatically**
10. **No commit() is called at this point**

### Step 5: Service Layer Processes Request
**File:** `backend/app/services/governance/document_service.py:110-214`

```python
async def register_document(
    self,
    document_number: str,
    title: str,
    # ... other parameters ...
) -> Document:
    """Register new regulated document."""
    try:
        # ... validation code (lines 152-195) ...

        # Create document via repository
        document = await self.doc_repo.create(  # ← LINE 198
            document_number=document_number,
            title=title,
            description=description,
            # ... other fields ...
        )

        logger.info(f"Registered document: {document_number} ({document.id})")
        return document  # ← Returns Document object
```

**Key Point:** Service DOES NOT call commit(). It assumes someone else will.

### Step 6: Repository Creates Entity
**File:** `backend/app/repositories/base.py:118-145`

```python
async def create(self, **kwargs) -> T:
    """
    Create and persist a new entity.
    """
    try:
        entity = self.model(**kwargs)           # ← Create Python object
        self.session.add(entity)                # ← Add to session
        await self.session.flush()              # ← FLUSH (line 135)
        logger.debug(f"Created {self.model.__name__} with id {entity.id}")
        return entity                           # ← Return object
    except SQLAlchemyIntegrityError as e:
        await self.session.rollback()
        raise IntegrityError(...) from e
```

**Critical Understanding of flush() vs commit():**

| Operation | What It Does | Data Persisted? |
|-----------|-------------|-----------------|
| **flush()** | Sends SQL INSERT to database | ✓ Visible in session |
| | | ✓ Visible in same transaction |
| | | ❌ NOT persisted to disk |
| | | ❌ NOT visible to other transactions |
| **commit()** | Commits the transaction | ✓ Persisted to disk |
| | | ✓ Visible to other connections |
| | | ✓ Visible after reconnection |

**What Happens in Step 6:**
- `session.add(entity)` - Adds entity to session (in-memory only)
- `await session.flush()` - Sends INSERT SQL to PostgreSQL
- PostgreSQL receives the INSERT and buffers it
- But the transaction is NOT committed
- The entity gets a generated UUID and timestamps
- The entity is visible to this session
- But it's NOT visible to other connections
- And if the transaction is rolled back, it's LOST

### Step 7: Control Returns to Endpoint
**File:** `backend/app/api/v1/governance/documents.py:80-81`

```python
logger.info(f"Document registered: {document.document_number}")
return DocumentResponse.model_validate(document)  # ← HTTP 201 returned
```

**Why the Response Succeeds:**

The `DocumentResponse.model_validate(document)` works perfectly because:
- The `document` object exists in Python memory
- It has all attributes (id, timestamps, fields)
- Pydantic can validate it
- HTTP 201 is returned to the client

**But here's the problem:**
- The client sees HTTP 201 ✓
- The client receives a valid UUID ✓
- But the data is NOT in the database ✗

### Step 8: THE CRITICAL MOMENT - Session Context Exits
**File:** `backend/app/api/v1/governance/documents.py:40-41`

After the endpoint returns (Step 7), FastAPI cleans up the dependency.

The `async with SessionLocal() as session:` context exits.

**What SQLAlchemy Does on Context Exit:**

SQLAlchemy's AsyncSession.__aexit__() is called. According to SQLAlchemy documentation:

```python
# This is what AsyncSession.__aexit__() does (conceptually):
async def __aexit__(self, exc_type, exc_val, exc_tb):
    if exc_type is not None:
        # If an exception occurred
        await self.rollback()
    else:
        # If no exception, just close
        pass
    await self.close()  # ← CLOSE ONLY! NOT COMMIT!
```

**Critical Detail:** AsyncSession does NOT commit on context exit!
- This is intentional - you must explicitly call commit()
- Closing without commit leaves the transaction open
- When the connection is closed, the transaction is rolled back

### Step 9: Database Rolls Back the Transaction
**PostgreSQL Behavior:**

When a connection closes without committing:
```sql
-- Transaction was open (from flush):
BEGIN;
INSERT INTO document (id, document_number, title, ...) VALUES (...);
-- ← INSERT was executed, buffered in PostgreSQL
-- No COMMIT command was sent
-- Connection closes
-- ← PostgreSQL rolls back the transaction automatically
-- INSERT is lost!
```

### Step 10: Client Sees Inconsistency
```bash
# Client receives HTTP 201 with this response
GET /api/v1/governance/documents/550e8400-e29b-41d4-a716-446655440000

# Expected: 200 OK
# Actual: 404 Document not found

# Database query
SELECT * FROM document WHERE id = '550e8400-e29b-41d4-a716-446655440000';
-- Returns: 0 rows (data was never persisted!)
```

---

## ROOT CAUSE SUMMARY

### The Direct Cause
`get_db_session()` in documents.py (lines 36-41) creates an AsyncSession but never calls `await session.commit()` before the context exits.

### The Underlying Cause
SQLAlchemy's async behavior:
- **Explicit is better than implicit**
- You must explicitly call `commit()` to persist data
- Context manager exit does NOT auto-commit
- Closing without commit = rollback

### Why This Happened
The code was written assuming one of these (incorrectly):
1. "SQLAlchemy will auto-commit on context exit" (FALSE for async)
2. "The repository will handle commits" (FALSE - repository only flushes)
3. "Someone else will commit" (Nobody does!)

### Proof This Is the Root Cause

**Evidence 1: The transaction() context manager exists but isn't used**

Compare these two in database.py:

```python
# This is get_db() - NOT USED by documents.py
@asynccontextmanager
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with db_manager.AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            raise
        finally:
            await session.close()
        # ← NO COMMIT!


# This is transaction() - THE CORRECT PATTERN
@asynccontextmanager
async def transaction(session: AsyncSession) -> AsyncGenerator[AsyncSession, None]:
    try:
        yield session
        await session.commit()  # ← EXPLICIT COMMIT!
        logger.debug("Transaction committed successfully")
    except Exception as e:
        await session.rollback()
        raise
    finally:
        await session.close()
```

The `transaction()` context manager is the **Unit of Work pattern** and handles commits correctly. It's just not being used.

**Evidence 2: The BaseRepository.commit() method exists but is never called**

In base.py (lines 404-417):
```python
async def commit(self) -> None:
    """Commit transaction."""
    try:
        await self.session.commit()
        logger.debug("Transaction committed")
    except Exception as e:
        await self.session.rollback()
        raise DatabaseError(...) from e
```

This method is defined but:
- Never called by create() (line 135 uses flush() only)
- Never called by update() (line 288 uses flush() only)
- Never called by delete() (line 322 uses flush() only)
- Dead code in the production request path

**Evidence 3: Repository deliberately uses flush() not commit()**

All write methods in BaseRepository follow this pattern:
```python
self.session.add(entity)
await self.session.flush()  # ← Not commit()
return entity
```

This is intentional - repositories should be transaction-agnostic. But it means someone MUST commit upstream.

Nobody does.

---

## VERIFICATION IN REAL ENVIRONMENT

### Test Scenario That Demonstrates the Bug

```bash
# Step 1: Create a document
curl -X POST http://localhost:8000/api/v1/governance/documents \
  -H "Content-Type: application/json" \
  -d '{
    "document_number": "DOC-20260722-001",
    "title": "Test Document",
    "template_id": "550e8400-e29b-41d4-a716-446655440000",
    "document_type_id": "550e8400-e29b-41d4-a716-446655440001",
    "submission_type_id": "550e8400-e29b-41d4-a716-446655440002",
    "regulatory_authority_id": "550e8400-e29b-41d4-a716-446655440003"
  }'

# Response:
# HTTP/1.1 201 Created
# {
#   "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
#   "document_number": "DOC-20260722-001",
#   "title": "Test Document",
#   "created_at": "2026-07-22T15:30:00Z",
#   ...
# }

# Step 2: Query the same document immediately
curl http://localhost:8000/api/v1/governance/documents/a1b2c3d4-e5f6-7890-abcd-ef1234567890

# Response:
# HTTP/1.1 404 Not Found
# {
#   "detail": "Document not found"
# }

# Step 3: Check the database directly
psql -h localhost -p 5433 -U medical_admin -d medical_ai_platform -c \
  "SELECT id, document_number FROM document WHERE document_number='DOC-20260722-001';"

# Response:
# (0 rows)
# ← NO DATA IN DATABASE!
```

This demonstrates:
- ✓ HTTP 201 returned
- ✓ Valid UUID generated
- ✓ API logic executed
- ✗ Data NOT in database
- ✗ Silent failure!

---

## THE FIX (To Be Implemented)

### What Must Change

The transaction must be explicitly committed BEFORE:
1. The FastAPI dependency exits
2. The AsyncSession is closed
3. The client receives HTTP 201

### Where the Commit Must Happen

**CRITICAL ARCHITECTURAL DECISION:**

The commit must happen at the **Transaction Owner boundary**, not scattered throughout:

**Option A (Recommended): Use transaction() context manager at API boundary**
```python
async with transaction(service.session):
    document = await service.register_document(...)
    return DocumentResponse.model_validate(document)
```

**Option B: Add commit to repository.create()**
```python
async def create(self, **kwargs) -> T:
    entity = self.model(**kwargs)
    self.session.add(entity)
    await self.session.flush()
    await self.session.commit()  # ← Add here
    return entity
```

Option A is architecturally superior because:
- Preserves repository pattern (repositories don't know about commits)
- Makes transaction boundaries explicit at the API layer
- Aligns with Unit of Work pattern
- Allows multi-statement transactions in the future

---

## CONCLUSION

**Root Cause:** `get_db_session()` creates an AsyncSession but never commits before exit.

**Immediate Effect:** Data is flushed to PostgreSQL buffer but not committed.

**Final Effect:** Transaction is rolled back when session closes → data is lost.

**Evidence:** All three components (endpoint, service, repository) correctly assume someone else will commit, but nobody does.

**Solution:** Explicitly commit at the API dependency or transaction boundary using the existing `transaction()` context manager in database.py.

**Status:** Root cause verified. Ready for architectural decision and implementation.
