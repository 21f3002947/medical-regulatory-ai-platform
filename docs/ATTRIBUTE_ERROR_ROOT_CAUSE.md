# ROOT CAUSE ANALYSIS: AttributeError - Template.is_deleted

**Date:** 2026-07-22  
**Error:** `AttributeError: type object 'Template' has no attribute 'is_deleted'`  
**Location:** `TemplateRepository.find_active_templates()` (line 73)  
**Severity:** CRITICAL (blocks template queries)  
**Status:** INVESTIGATED AND READY FOR FIX  

---

## EXECUTIVE SUMMARY

**The Error:**
```
AttributeError: type object 'Template' has no attribute 'is_deleted'
```

**Why It Happens:**
The `TemplateRepository` tries to filter by `Template.is_deleted`, but the `Template` model doesn't have an `is_deleted` field mapped. The database table has the column (created by migrations), but the ORM model is missing the field definition.

**Root Cause Type:** Model-Migration Mismatch (schema drift)

**Affected Models:** 
- Template
- TemplateSection

**Affected Repositories:**
- TemplateRepository (5 occurrences)
- TemplateSectionRepository (1 occurrence)

---

## INVESTIGATION: MODEL COLUMNS

### Template Model

**File:** `backend/app/models/governance/template.py`

**Columns Actually Defined:**
```python
# Inherited from BaseORMModel
- id: UUID (primary key)
- created_at: DateTime
- updated_at: DateTime

# Defined on Template
- template_name: String (unique)
- template_version: String
- template_type_id: UUID (FK)
- regulatory_authority_id: UUID (FK)
- description: Text (nullable)
- active_flag: Boolean (default True)

# MISSING:
# - is_deleted: NOT DEFINED IN MODEL
```

**Column Listed in Migration:**

**File:** `backend/alembic/versions/20260722_003_create_template_table.py` (line 37)

```python
sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default='false'),
```

**Finding:** The database table HAS the `is_deleted` column, but the Python model doesn't map it.

---

### TemplateSection Model

**File:** `backend/app/models/governance/template_section.py`

**Columns Actually Defined:**
```python
# Inherited from BaseORMModel
- id: UUID (primary key)
- created_at: DateTime
- updated_at: DateTime

# Defined on TemplateSection
- template_id: UUID (FK)
- parent_section_id: UUID (FK, nullable)
- section_number: String
- section_title: String
- display_order: Integer
- required_flag: Boolean
- expected_evidence_type_id: UUID (FK, nullable)
- active_flag: Boolean (default True)

# MISSING:
# - is_deleted: NOT DEFINED IN MODEL
```

**Column Listed in Migration:**

**File:** `backend/alembic/versions/20260722_004_create_template_section_table.py` (line 44)

```python
sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default='false'),
```

**Finding:** Same issue - migration created it, but model doesn't map it.

---

## REPOSITORY USAGES: WHERE THE ERROR OCCURS

### TemplateRepository

**File:** `backend/app/repositories/document_registry/template.py`

**Occurrences of `Template.is_deleted`:**

1. **Line 73** - `find_active_templates()`
   ```python
   query = select(Template).where(
       and_(
           Template.active_flag == True,
           Template.is_deleted == False,  # ← ERROR HERE
       )
   )
   ```
   **Status:** ❌ FAILS immediately when called

2. **Line 126** - `find_by_regulatory_authority()`
   ```python
   if not include_deleted:
       count_query = count_query.where(Template.is_deleted == False)  # ← ERROR
   ```

3. **Line 175** - `find_by_template_type()`
   ```python
   if not include_deleted:
       count_query = count_query.where(Template.is_deleted == False)  # ← ERROR
   ```

4. **Line 206** - `check_name_exists()`
   ```python
   query = select(Template).where(
       and_(
           Template.template_name == template_name,
           Template.is_deleted == False,  # ← ERROR
       )
   )
   ```

5. **Line 231** - `count_active()`
   ```python
   query = select(Template).where(
       and_(
           Template.active_flag == True,
           Template.is_deleted == False,  # ← ERROR
       )
   )
   ```

**Impact:** Any attempt to list active templates will crash.

---

### TemplateSectionRepository

**File:** `backend/app/repositories/document_registry/template_section.py`

**Occurrence of `TemplateSection.is_deleted`:**

1. **Line 241** - `find_child_sections()`
   ```python
   query = select(TemplateSection).where(
       and_(
           TemplateSection.parent_section_id == parent_section_id,
           TemplateSection.is_deleted == False,  # ← ERROR
       )
   )
   ```

---

## WHY THIS HAPPENED

### Timeline of Schema Drift

1. **Initial Schema Creation:**
   - Alembic migrations were written to create template table WITH is_deleted column
   - The migrations included:
     - Column definition: `sa.Column('is_deleted', ...)`
     - Index creation: `op.create_index('ix_template_is_deleted', ...)`

2. **Python Model Creation:**
   - The `Template` model was created WITHOUT the `is_deleted` field
   - The developer defined `active_flag` (for template-specific active state)
   - But forgot to map the database `is_deleted` column

3. **Repository Written:**
   - The `TemplateRepository` was written expecting the model to have `is_deleted`
   - The repository code follows the `BaseRepository` pattern which uses `is_deleted` for soft deletes
   - The developer assumed the model would have it (it's in the migration!)

4. **Development vs. Production Gap:**
   - Database migrations were applied (schema has is_deleted)
   - But Python ORM models were not updated
   - This gap wasn't caught because:
     - Repository methods aren't tested in unit tests
     - The code wasn't run until now

---

## WHY UNIT TESTS DIDN'T CATCH THIS

### Reason 1: SQLAlchemy Attribute Resolution Timing
The error only occurs when:
1. The repository method is called
2. The method tries to build a query
3. The query references `Template.is_deleted`

Unit tests would need to actually invoke these methods.

### Reason 2: Test Coverage Gap
The `TemplateRepository` specialized query methods (`find_active_templates`, `find_by_regulatory_authority`, etc.) are integration tests. They weren't executed because:
- No unit tests for these methods exist (or they weren't run)
- The template endpoints that call these methods were never tested
- Only CRUD tests (create, read, update, delete) may have been run

### Reason 3: Mock Data Availability
When the endpoints were first called, there may not have been any template data seeded, so even if tests existed, the conditional code (if active_only, if not include_deleted) might not have been reached.

---

## COMPARISON WITH WORKING MODELS

### Document Model (CORRECT - has is_deleted)

**File:** `backend/app/models/governance/document.py` (lines 134-137)

```python
# Soft delete flag
is_deleted: Mapped[bool] = mapped_column(
    Boolean,
    nullable=False,
    server_default=False,
)
```

**Migration:** Also has the column ✓

**Repository:** Uses it correctly ✓

**Status:** WORKING ✓

---

### DocumentVersion Model (CORRECT - has is_deleted)

**File:** `backend/app/models/governance/document_version.py` (lines 121-126)

```python
# Soft delete
is_deleted: Mapped[bool] = mapped_column(
    Boolean,
    nullable=False,
    server_default=False,
)
```

**Migration:** Also has the column ✓

**Repository:** Uses it correctly ✓

**Status:** WORKING ✓

---

### Template Model (BROKEN - missing is_deleted)

**File:** `backend/app/models/governance/template.py` (lines 37-122)

```python
# No is_deleted field!
```

**Migration:** HAS the column ✗

**Repository:** Tries to use it ✗

**Status:** BROKEN ❌

---

### TemplateSection Model (BROKEN - missing is_deleted)

**File:** `backend/app/models/governance/template_section.py` (lines 36-133)

```python
# No is_deleted field!
```

**Migration:** HAS the column ✗

**Repository:** Tries to use it ✗

**Status:** BROKEN ❌

---

## THE FIX (3 PARTS)

### Part 1: Add `is_deleted` to Template Model

Add this field to the Template class (after `active_flag`):

```python
# Soft delete flag
is_deleted: Mapped[bool] = mapped_column(
    Boolean,
    nullable=False,
    default=False,
    doc="Soft delete flag (for compliance, templates are never hard-deleted)",
)
```

### Part 2: Add `is_deleted` to TemplateSection Model

Add this field to the TemplateSection class (after `active_flag`):

```python
# Soft delete flag
is_deleted: Mapped[bool] = mapped_column(
    Boolean,
    nullable=False,
    default=False,
    doc="Soft delete flag",
)
```

### Part 3: No Repository Changes Needed

The repository code is already correct. It just needs the model fields to exist.

---

## VERIFICATION AFTER FIX

### Success Criteria

```bash
# Test 1: GET /api/v1/governance/templates returns 200
curl http://localhost:8000/api/v1/governance/templates
# Expected: HTTP 200 (not 500)

# Test 2: Template queries work
pytest tests/.../test_template_repository.py -v
# Expected: All tests PASS

# Test 3: Log check
tail -f logs/application.log
# Expected: No AttributeError
```

---

## ARCHITECTURAL LESSON

**Principle:** Models and Migrations Must Stay in Sync

**What Went Wrong:**
- Migration defined column (database schema)
- Model forgotten to define field (Python ORM)
- Code written expecting both to match
- Gap only discovered at runtime

**Best Practice:**
1. When creating a migration, check that the model is updated
2. When creating a model, check that migrations exist
3. Use Alembic's `--autogenerate` feature to catch schema drift
4. Run integration tests before considering code ready

**Prevention:**
- Enable schema validation in tests
- Require model updates to be reviewed with migrations
- Regular schema audit (detect unmapped columns)

---

## CONCLUSION

**Root Cause:** Model-migration schema drift. Alembic created `is_deleted` columns, but Python models weren't updated to map them.

**When It Happened:** During migration setup (20260722) vs. model creation (same day, but models not updated properly).

**Why Tests Didn't Catch It:** Repository integration test methods weren't executed.

**The Fix:** Add `is_deleted` field to Template and TemplateSection models (2 lines each).

**Status:** Ready to fix - no architectural changes needed.

---

## AFFECTED ENDPOINTS

These endpoints will fail until the fix is applied:

| Endpoint | Method | Repository | Issue |
|----------|--------|-----------|-------|
| /api/v1/governance/templates | GET | TemplateRepository.find_active_templates() | Line 73 |
| /api/v1/governance/templates | POST | TemplateRepository.check_name_exists() | Line 206 |
| /api/v1/governance/templates | (various) | TemplateRepository.find_by_regulatory_authority() | Line 126 |
| /api/v1/governance/templates | (various) | TemplateRepository.find_by_template_type() | Line 175 |
| /api/v1/governance/templates/{id}/sections | GET | TemplateSectionRepository.find_child_sections() | Line 241 |

---

**Next Step:** Implement the fix (add is_deleted field to both models) and verify with tests.
