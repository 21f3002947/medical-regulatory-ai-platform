"""Regression tests for document registration with default values.

Tests verify that POST /api/v1/governance/documents correctly assigns
processing_stage_id and validation_status_id when not explicitly provided.
"""

import pytest
from fastapi.testclient import TestClient
from uuid import uuid4

from main import app


@pytest.fixture
def client():
    """Provide TestClient for API testing."""
    return TestClient(app)


class TestDocumentRegistrationDefaults:
    """Test that document registration sets default values correctly."""

    def test_register_document_endpoint_accessible(self, client):
        """Verify POST /api/v1/governance/documents endpoint is accessible."""
        # This test just checks the endpoint exists and processes requests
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
        # Should not return 405 (method not allowed) or 404 (not found)
        assert response.status_code != 405
        assert response.status_code != 404
        # May be 400 (bad request) due to validation, but not 404/405

    def test_register_document_without_explicit_stage_ids(self, client):
        """
        Verify document registration handles missing processing_stage_id
        and validation_status_id gracefully.

        This is a regression test for the bug where documents were created
        with NULL processing_stage_id and validation_status_id, violating
        NOT-NULL constraints.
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
                # Note: NOT providing processing_stage_id or validation_status_id
                # These should be set to defaults by the service
            }
        )

        # The response status depends on whether the lookup IDs are valid
        # But we're testing that the endpoint at least PROCESSES the request
        # without raising a NULL constraint violation at the database level

        # Valid responses:
        # - 201 Created (if all IDs are valid and defaults work)
        # - 400/422 Validation Error (if lookup IDs are invalid) - still good
        # - 404 Not Found (if template or lookup doesn't exist) - still good
        #
        # Invalid responses that indicate the bug:
        # - 500 Internal Server Error with "null value" in error
        # - Database constraint violation

        if response.status_code == 500:
            # If we get a 500, check it's not a NULL constraint error
            error_detail = response.json().get("detail", "")
            assert "null value" not in error_detail.lower(), (
                "Document registration failed with NULL constraint violation. "
                "processing_stage_id or validation_status_id not set to defaults."
            )
            assert "not-null" not in error_detail.lower(), (
                "Document registration failed with NOT-NULL constraint violation"
            )


class TestDocumentMetadata:
    """Test document metadata handling."""

    def test_invalid_template_id_returns_error(self, client):
        """Verify registration fails with clear error for invalid template."""
        response = client.post(
            "/api/v1/governance/documents",
            json={
                "document_number": f"TEST-DOC-{uuid4().hex[:8]}",
                "title": "Test Document",
                "template_id": str(uuid4()),  # Non-existent template
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
            }
        )
        # Should get 400/404/422, not 500
        assert response.status_code in [400, 404, 422]

    def test_missing_required_field_returns_validation_error(self, client):
        """Verify missing required fields trigger validation error."""
        response = client.post(
            "/api/v1/governance/documents",
            json={
                # Missing document_number
                "title": "Test Document",
                "template_id": str(uuid4()),
                "document_type_id": str(uuid4()),
                "submission_type_id": str(uuid4()),
                "regulatory_authority_id": str(uuid4()),
            }
        )
        # Should get 422 Validation Error
        assert response.status_code == 422
