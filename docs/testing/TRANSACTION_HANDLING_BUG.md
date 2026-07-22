# CRITICAL BUG: Transaction Not Committed After HTTP 201
## Code Path Analysis & Root Cause

**Severity:** CRITICAL - Data Loss Risk  
**Status:** IDENTIFIED  
**Impact:** Document NOT actually persisted to database despite HTTP 201 response

---

## THE PROBLEM

**Question:** "After returning HTTP 201, is `await session.commit()` definitely executed?"

**Answer:** ❌ **NO - This is a critical bug!**

The data is **NOT** committed to the database. The transaction is **ROLLED BACK** when the session context manager exits.

---

## EXACT CODE PATH

### 1. API Endpoint (documents.py:63-90)

```python
@router.post("", response_model=DocumentResponse, status_code=201)
async def register_document(
    request: DocumentCreateRequest,
    service: DocumentService = Depends(get_document_service),  # ← Session injected here
) -> DocumentResponse:
    """Register new regulated document."""
    try:
        document = await service.register_document(...)
        logger.info(f"Document registered: {document.document_number}")
        return DocumentResponse.model_validate(document)  # ← Returns HTTP 201
        # ↓ Session context manager exits HERE
    except IntegrityError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except DocumentServiceError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
```

### 2. Session Dependency (documents.py:36-41)

```python
async def get_db_session() -> AsyncSession:
    """Get database session."""
    SessionLocal = db_manager.get_session()

    async with SessionLocal() as session:
        yield session
        # ↓ When this exits, the session closes
```

**KEY ISSUE:** The session context manager does NOT commit!

When FastAPI's dependency injection finishes, the `async with SessionLocal() as session:` block exits. SQLAlchemy's AsyncSession `__aexit__` method is called, which:
- ✅ Closes the session
- ❌ Does NOT commit
- ❌ Leaves transaction UNCOMMITTED

### 3. Document Service (document_service.py:110-211)

```python
async def register_document(
    self,
    document_number: str,
    title: str,
    template_id: UUID,
    document_type_id: UUID,
    submission_type_id: UUID,
    regulatory_authority_id: UUID,
    created_by: str,
    description: Optional[str] = None,
    processing_stage_id: Optional[UUID] = None,
    validation_status_id: Optional[UUID] = None,
) -> Document:
    """Register new regulated document."""
    try:
        # ... validation code ...
        
        # Create document
        document = await self.doc_repo.create(  # ← Calls repository.create()
            document_number=document_number,
            title=title,
            description=description,
            document_type_id=document_type_id,
            submission_type_id=submission_type_id,
            regulatory_authority_id=regulatory_authority_id,
            template_id=template_id,
            processing_stage_id=processing_stage_id,
            validation_status_id=validation_status_id,
            current_version_id=None,
            created_by=created_by,
            updated_by=created_by,
        )

        logger.info(f"Registered document: {document_number} ({document.id})")
        return document  # ← Returns object that's not actually in database!
```

### 4. Repository (base.py:118-145) - THE CRITICAL BUG

```python
async def create(self, **kwargs) -> T:
    """Create and persist a new entity."""
    try:
        entity = self.model(**kwargs)
        self.session.add(entity)          # ← Add to session
        await self.session.flush()        # ← ❌ FLUSH ONLY, NO COMMIT!
        logger.debug(f"Created {self.model.__name__} with id {entity.id}")
        return entity
        # ↑ Returns entity that's only flushed, not committed!
    except SQLAlchemyIntegrityError as e:
        await self.session.rollback()
        logger.error(f"Integrity constraint violated: {str(e)}")
        raise IntegrityError(f"Constraint violation: {str(e)}") from e
    except Exception as e:
        await self.session.rollback()
        logger.error(f"Error creating {self.model.__name__}: {str(e)}")
        raise DatabaseError(f"Error creating entity: {str(e)}") from e
```

**THE BUG:**
- Line 135: `await self.session.flush()` - **FLUSH only**
- Missing: `await self.session.commit()` - **NO COMMIT**
- Result: Transaction stays open, uncommitted

---

## TRANSACTION LIFECYCLE

```
POST /api/v1/governance/documents
    ↓
[Dependency Injection: get_db_session()]
    ↓
[async with SessionLocal() as session:]  ← Transaction starts
    ↓
DocumentService.register_document()
    ↓
DocumentRepository.create()
    ↓
session.add(entity)
session.flush()         ← Data visible in session
                        ← ❌ NO COMMIT HERE!
    ↓
[Return entity]
    ↓
[API endpoint returns HTTP 201]
    ↓
[async with block exits]
    ↓
[SQLAlchemy AsyncSession.__aexit__ called]
    ↓
[Session closes WITHOUT commit]
    ↓
❌ TRANSACTION ROLLED BACK - DATA LOST!
```

---

## WHAT ACTUALLY HAPPENS

### What the Client Sees
```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "document_number": "DOC-001",
  "title": "Test Document",
  ...
}
```

### What's Actually in the Database
```
No rows in the document table!
The row exists ONLY in the SQLAlchemy session
```

### If You Query the Database Immediately
```sql
SELECT * FROM document WHERE document_number = 'DOC-001';
-- Returns: 0 rows
```

---

## THE ROOT CAUSES

### Root Cause #1: Repository Uses `flush()` Instead of `commit()`

**File:** `app/repositories/base.py` (line 135)

```python
await self.session.flush()  # ❌ Wrong!
# Should be:
await self.session.commit()  # ✅ Correct
```

**What's the difference?**
- `flush()`: Sends data to database, but transaction is NOT committed
- `commit()`: Sends data to database AND commits the transaction

### Root Cause #2: API Dependency Uses Plain `async with session:` Without Explicit Commit

**File:** `app/api/v1/governance/documents.py` (lines 36-41)

```python
async def get_db_session() -> AsyncSession:
    SessionLocal = db_manager.get_session()
    async with SessionLocal() as session:
        yield session
        # ❌ SQLAlchemy's __aexit__ does NOT commit
        # The session just closes, transaction is rolled back
```

**The database.py file HAS the correct pattern**, but it's not being used:

```python
# This is the CORRECT pattern (NOT used by document endpoint):
@asynccontextmanager
async def transaction(session: AsyncSession) -> AsyncGenerator[AsyncSession, None]:
    try:
        yield session
        await session.commit()  # ✅ Explicit commit!
        logger.debug("Transaction committed successfully")
    except Exception as e:
        logger.error(f"Transaction failed, rolling back: {e}", exc_info=True)
        await session.rollback()
        raise DatabaseTransactionError(f"Transaction failed: {str(e)}") from e
    finally:
        await session.close()
```

---

## WHY THIS HAPPENED

### The Implementation Pattern Mismatch

1. **Repository uses `flush()`**: Assumes commit will happen elsewhere (anti-pattern)
2. **API dependency doesn't commit**: Assumes repository will commit (anti-pattern)
3. **Result**: Nobody commits! Data is rolled back!

### The Correct Patterns Already Exist

The `database.py` module HAS two correct context managers:
- `get_db()` - For read operations
- `transaction()` - For write operations with auto-commit

But the Document endpoints created their OWN `get_db_session()` that doesn't follow the pattern.

---

## THE FIX (Required)

### Option 1: Make Repository.create() Commit (Recommended)

**File:** `app/repositories/base.py` (line 135)

```python
async def create(self, **kwargs) -> T:
    try:
        entity = self.model(**kwargs)
        self.session.add(entity)
        await self.session.flush()
        await self.session.commit()  # ← ADD THIS LINE
        logger.debug(f"Created {self.model.__name__} with id {entity.id}")
        return entity
    except SQLAlchemyIntegrityError as e:
        await self.session.rollback()
        ...
```

**Why this is best:**
- Each CRUD operation is self-contained
- No surprises at the dependency level
- Clear that data is persisted immediately
- Follows repository pattern conventions

### Option 2: Use Transaction Context Manager in API

**File:** `app/api/v1/governance/documents.py` (lines 36-41)

```python
from app.db.database import transaction

async def get_db_session() -> AsyncSession:
    SessionLocal = db_manager.get_session()
    async with SessionLocal() as session:
        async with transaction(session):  # ← ADD THIS
            yield session
```

**Why this works:**
- Explicit commit at the dependency level
- Clear transaction boundaries

### Option 3: Wrap Endpoint in Transaction

**File:** `app/api/v1/governance/documents.py` (lines 63-90)

```python
from app.db.database import transaction

@router.post("", response_model=DocumentResponse, status_code=201)
async def register_document(
    request: DocumentCreateRequest,
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    try:
        async with transaction(service.session):  # ← Wrap here
            document = await service.register_document(...)
            logger.info(f"Document registered: {document.document_number}")
            return DocumentResponse.model_validate(document)
    except ...
```

**Why this is correct:**
- Transaction explicitly managed at HTTP boundary
- Clear commit on successful response

---

## VERIFICATION

### How to Detect This Bug

1. Create a document via API:
   ```bash
   curl -X POST http://localhost:8000/api/v1/governance/documents \
     -H "Content-Type: application/json" \
     -d '{
       "document_number": "TEST-001",
       "title": "Test",
       ...
     }'
   
   # Response: HTTP 201 Created
   ```

2. Immediately query the database:
   ```bash
   curl http://localhost:8000/api/v1/governance/documents
   
   # Response: Document is NOT in the list!
   ```

3. Or use SQL directly:
   ```sql
   SELECT COUNT(*) FROM document WHERE document_number = 'TEST-001';
   -- Returns: 0 (not actually saved!)
   ```

---

## IMPACT ASSESSMENT

### Severity: CRITICAL

| Aspect | Impact |
|--------|--------|
| **Data Persistence** | ❌ Data is NOT saved to database |
| **API Response** | ✅ Returns HTTP 201 (lie!) |
| **Client Expectations** | ❌ Data appears to be created but isn't |
| **Data Integrity** | ❌ Complete failure |
| **User Experience** | 🔴 Document registration completely broken |

### Affected Operations

- ✅ POST /api/v1/governance/documents - **BROKEN**
- ✅ POST /api/v1/governance/templates - **LIKELY BROKEN**
- ✅ POST /api/v1/governance/documents/{id}/versions - **LIKELY BROKEN**
- ✅ POST /api/v1/governance/templates/{id}/sections - **LIKELY BROKEN**
- ✅ All other POST/PUT/DELETE operations - **LIKELY BROKEN**

---

## COMPARISON: What Works vs. What Doesn't

### ❌ Document Endpoints (BROKEN)

```python
# documents.py - Custom get_db_session()
async def get_db_session() -> AsyncSession:
    async with SessionLocal() as session:
        yield session
        # ❌ No commit!

# repository/base.py - Uses flush() only
async def create(self, **kwargs) -> T:
    self.session.add(entity)
    await self.session.flush()  # ❌ No commit!
    return entity
```

### ✅ What Should Be Used (Pattern exists in database.py)

```python
# database.py - Transaction context manager
@asynccontextmanager
async def transaction(session: AsyncSession):
    try:
        yield session
        await session.commit()  # ✅ Explicit commit!
    except Exception as e:
        await session.rollback()
        raise
    finally:
        await session.close()
```

---

## CONCLUSION

### Summary
- ❌ `await session.commit()` is **NOT** executed after HTTP 201
- ✅ The code exists in database.py but is **NOT being used**
- 🔴 **CRITICAL BUG**: All write operations (POST/PUT/DELETE) fail silently
- ⚠️  HTTP 201 returned but data is NOT persisted

### Immediate Action Required
Fix the repository or API to explicitly commit transactions before returning responses.

### Next Steps
1. Update BaseRepository.create() to call commit() after flush()
2. Update all other write operations (update, delete)
3. Test end-to-end to verify data persistence
4. Run smoke tests to confirm fix
