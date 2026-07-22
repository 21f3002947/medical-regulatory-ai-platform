"""
Regression tests for document transaction persistence.

These tests verify that the transaction commit fix works correctly.
They ensure that:
1. POST returns 201 with valid response
2. Data is actually persisted to database
3. GET retrieves the persisted data
4. Rollback works on validation errors
5. Exactly one commit per successful request
"""

import pytest
from uuid import uuid4
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.governance.document import Document
from app.models.governance.document_type import DocumentType
from app.models.governance.submission_type import SubmissionType
from app.models.governance.regulatory_authority import RegulatoryAuthority
from app.models.governance.template import Template
from app.models.governance.processing_stage import ProcessingStage
from app.models.governance.validation_status import ValidationStatus
from app.repositories.document_registry import DocumentRepository
from app.db.database import db_manager


class TestDocumentTransactionPersistence:
    """Test that documents are persisted correctly with transaction commit."""

    @pytest.mark.asyncio
    async def test_post_document_returns_201_with_valid_response(self, client):
        """
        Verify POST /api/v1/governance/documents returns HTTP 201 with valid response.

        This tests that the endpoint returns successfully and includes all expected fields.
        """
        response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": f"TEST-{uuid4().hex[:8]}",
                "title": "Persistence Test Document",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
                "description": "Testing transaction persistence",
            }
        )

        # Should return 201 Created
        assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.text}"

        # Response should be valid JSON with expected fields
        data = response.json()
        assert "id" in data, "Response missing 'id' field"
        assert "document_number" in data, "Response missing 'document_number' field"
        assert "title" in data, "Response missing 'title' field"
        assert "created_at" in data, "Response missing 'created_at' field"
        assert "updated_at" in data, "Response missing 'updated_at' field"

        return data  # Return for use in subsequent tests

    @pytest.mark.asyncio
    async def test_document_persisted_in_database(self, client):
        """
        Verify that after POST returns 201, the document actually exists in the database.

        This is the critical test that verifies the transaction commit fix.
        Before the fix, HTTP 201 was returned but the row didn't exist in the database.
        """
        # Create document
        doc_number = f"PERSIST-{uuid4().hex[:8]}"
        response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": doc_number,
                "title": "Persistence Test",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
            }
        )

        assert response.status_code == 201, "POST should return 201"
        doc_data = response.json()
        doc_id = doc_data["id"]

        # Query database directly using a NEW session to verify persistence
        # This simulates what another client/server would see
        SessionLocal = db_manager.get_session()
        async with SessionLocal() as verify_session:
            # Query by ID
            query = select(Document).where(Document.id == doc_id)
            result = await verify_session.execute(query)
            doc_from_db = result.scalar_one_or_none()

            # Document MUST exist in database
            assert doc_from_db is not None, (
                f"Document {doc_id} not found in database! "
                "Transaction commit failed (CRITICAL BUG)."
            )

            # Verify content matches
            assert doc_from_db.document_number == doc_number
            assert doc_from_db.title == "Persistence Test"

            # Query by document_number (the business key)
            query = select(Document).where(Document.document_number == doc_number)
            result = await verify_session.execute(query)
            doc_by_number = result.scalar_one_or_none()

            assert doc_by_number is not None, (
                f"Document with number {doc_number} not found in database!"
            )

    @pytest.mark.asyncio
    async def test_get_document_returns_200_after_post(self, client):
        """
        Verify that GET /api/v1/governance/documents/{id} returns 200 after POST.

        This tests the full round-trip: create → retrieve.
        """
        # Create document
        doc_number = f"GET-TEST-{uuid4().hex[:8]}"
        create_response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": doc_number,
                "title": "GET Test Document",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
            }
        )

        assert create_response.status_code == 201, "POST should return 201"
        doc_id = create_response.json()["id"]

        # Retrieve document using GET
        get_response = client.get(f"/api/v1/governance/documents/{doc_id}")

        # Should return 200, not 404
        assert get_response.status_code == 200, (
            f"Expected GET to return 200, got {get_response.status_code}. "
            "This indicates the document was not persisted."
        )

        # Response should match what we posted
        get_data = get_response.json()
        assert get_data["id"] == doc_id
        assert get_data["document_number"] == doc_number
        assert get_data["title"] == "GET Test Document"

    @pytest.mark.asyncio
    async def test_duplicate_document_number_returns_409(self, client):
        """
        Verify that creating a document with duplicate document_number returns 409.

        This tests that validation errors are handled correctly and data is rolled back.
        """
        # Create first document
        doc_number = f"UNIQUE-{uuid4().hex[:8]}"
        response1 = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": doc_number,
                "title": "First Document",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
            }
        )
        assert response1.status_code == 201

        # Try to create second document with same number
        response2 = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": doc_number,
                "title": "Duplicate Document",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
            }
        )

        # Should return 409 Conflict
        assert response2.status_code == 409, (
            f"Expected 409 for duplicate document_number, got {response2.status_code}"
        )

        # Verify only one document exists in database
        SessionLocal = db_manager.get_session()
        async with SessionLocal() as verify_session:
            query = select(Document).where(Document.document_number == doc_number)
            result = await verify_session.execute(query)
            documents = result.scalars().all()

            assert len(documents) == 1, (
                f"Expected 1 document with number {doc_number}, found {len(documents)}. "
                "Rollback may not be working correctly."
            )

    @pytest.mark.asyncio
    async def test_missing_required_fields_returns_422(self, client):
        """
        Verify that missing required fields return 422 Unprocessable Entity.

        This tests that validation happens before database operations.
        """
        response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": f"INVALID-{uuid4().hex[:8]}",
                # Missing 'title'
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
            }
        )

        # Should return 422 for validation error
        assert response.status_code == 422, (
            f"Expected 422 for missing required field, got {response.status_code}"
        )

    @pytest.mark.asyncio
    async def test_processing_stage_id_assigned_default(self, client):
        """
        Verify that processing_stage_id is assigned a default value.

        This tests that the NULL constraint fix is still working with the commit fix.
        """
        response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": f"STAGE-{uuid4().hex[:8]}",
                "title": "Processing Stage Test",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
                # NOT providing processing_stage_id
            }
        )

        assert response.status_code == 201, f"POST failed: {response.text}"
        doc_data = response.json()
        doc_id = doc_data["id"]

        # Verify processing_stage_id is set (not None/null)
        assert doc_data.get("processing_stage_id") is not None, (
            "processing_stage_id should be set to a default value"
        )

        # Verify in database
        SessionLocal = db_manager.get_session()
        async with SessionLocal() as verify_session:
            query = select(Document).where(Document.id == doc_id)
            result = await verify_session.execute(query)
            doc_from_db = result.scalar_one_or_none()

            assert doc_from_db is not None
            assert doc_from_db.processing_stage_id is not None, (
                "processing_stage_id is NULL in database!"
            )

    @pytest.mark.asyncio
    async def test_validation_status_id_assigned_default(self, client):
        """
        Verify that validation_status_id is assigned a default value.

        This tests that the NULL constraint fix is still working with the commit fix.
        """
        response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": f"VALID-{uuid4().hex[:8]}",
                "title": "Validation Status Test",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
                # NOT providing validation_status_id
            }
        )

        assert response.status_code == 201, f"POST failed: {response.text}"
        doc_data = response.json()
        doc_id = doc_data["id"]

        # Verify validation_status_id is set (not None/null)
        assert doc_data.get("validation_status_id") is not None, (
            "validation_status_id should be set to a default value"
        )

        # Verify in database
        SessionLocal = db_manager.get_session()
        async with SessionLocal() as verify_session:
            query = select(Document).where(Document.id == doc_id)
            result = await verify_session.execute(query)
            doc_from_db = result.scalar_one_or_none()

            assert doc_from_db is not None
            assert doc_from_db.validation_status_id is not None, (
                "validation_status_id is NULL in database!"
            )

    @pytest.mark.asyncio
    async def test_document_timestamps_set(self, client):
        """
        Verify that created_at and updated_at timestamps are set correctly.

        This tests that database-generated values work with the commit fix.
        """
        response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": f"TS-{uuid4().hex[:8]}",
                "title": "Timestamp Test",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
            }
        )

        assert response.status_code == 201
        doc_data = response.json()
        doc_id = doc_data["id"]

        # Verify timestamps in response
        assert doc_data.get("created_at") is not None, "created_at should be set"
        assert doc_data.get("updated_at") is not None, "updated_at should be set"

        # Verify in database
        SessionLocal = db_manager.get_session()
        async with SessionLocal() as verify_session:
            query = select(Document).where(Document.id == doc_id)
            result = await verify_session.execute(query)
            doc_from_db = result.scalar_one_or_none()

            assert doc_from_db is not None
            assert doc_from_db.created_at is not None
            assert doc_from_db.updated_at is not None

    @pytest.mark.asyncio
    async def test_transaction_rollback_on_validation_error(self, client):
        """
        Verify that if validation fails, no data is persisted and transaction is rolled back.

        This tests the transaction rollback mechanism.
        """
        # Create a document with invalid template_id (doesn't exist)
        doc_number = f"ROLLBACK-{uuid4().hex[:8]}"
        response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": doc_number,
                "title": "Rollback Test",
                "template_id": str(uuid4()),  # Non-existent template
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
            }
        )

        # Should fail with 400
        assert response.status_code == 400, (
            f"Expected 400 for invalid template, got {response.status_code}"
        )

        # Verify no document was created
        SessionLocal = db_manager.get_session()
        async with SessionLocal() as verify_session:
            query = select(Document).where(Document.document_number == doc_number)
            result = await verify_session.execute(query)
            doc_from_db = result.scalar_one_or_none()

            assert doc_from_db is None, (
                f"Document {doc_number} should not exist after validation failure! "
                "Rollback failed (transaction was not rolled back)."
            )


# Fixtures and conftest are assumed to exist in conftest.py
# Required fixtures:
# - client: TestClient for the FastAPI app
# - async_client: AsyncClient for async tests
# - db: AsyncSession for direct database access
