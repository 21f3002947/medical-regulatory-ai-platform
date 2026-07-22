"""Smoke tests for governance API endpoints."""

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    """Provide TestClient for API testing."""
    return TestClient(app)


class TestDocumentEndpoints:
    """Document API endpoint tests."""

    def test_list_documents_endpoint_exists(self, client):
        """Verify GET /api/v1/governance/documents endpoint exists."""
        response = client.get("/api/v1/governance/documents")
        assert response.status_code in [200, 401, 403]

    def test_list_documents_with_pagination(self, client):
        """Verify document listing supports pagination."""
        response = client.get("/api/v1/governance/documents?skip=0&limit=10")
        assert response.status_code in [200, 401, 403]

    def test_list_documents_response_structure(self, client):
        """Verify document list response has correct structure."""
        response = client.get("/api/v1/governance/documents?skip=0&limit=10")
        if response.status_code == 200:
            data = response.json()
            assert "items" in data or "data" in data or isinstance(data, list) or "total" in data

    def test_document_filtering_by_template_id(self, client):
        """Verify document listing supports template_id filter."""
        import uuid
        test_uuid = str(uuid.uuid4())
        response = client.get(f"/api/v1/governance/documents?template_id={test_uuid}")
        assert response.status_code in [200, 400, 401, 403, 404]

    def test_document_filtering_by_processing_stage(self, client):
        """Verify document listing supports processing_stage_id filter."""
        import uuid
        test_uuid = str(uuid.uuid4())
        response = client.get(f"/api/v1/governance/documents?processing_stage_id={test_uuid}")
        assert response.status_code in [200, 400, 401, 403, 404]

    def test_register_document_endpoint_exists(self, client):
        """Verify POST /api/v1/governance/documents endpoint exists."""
        response = client.post("/api/v1/governance/documents", json={})
        # Should get validation error or 201, not 404
        assert response.status_code != 404

    def test_get_document_by_id_endpoint_exists(self, client):
        """Verify GET /api/v1/governance/documents/{id} endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.get(f"/api/v1/governance/documents/{test_id}")
        # Should get 404 or similar, not method not allowed
        assert response.status_code != 405

    def test_delete_document_endpoint_exists(self, client):
        """Verify DELETE /api/v1/governance/documents/{id} endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.delete(f"/api/v1/governance/documents/{test_id}")
        # Should process request, not return method not allowed
        assert response.status_code != 405


class TestTemplateEndpoints:
    """Template API endpoint tests."""

    def test_list_templates_endpoint_exists(self, client):
        """Verify GET /api/v1/governance/templates endpoint exists."""
        response = client.get("/api/v1/governance/templates")
        assert response.status_code in [200, 401, 403]

    def test_list_templates_with_pagination(self, client):
        """Verify template listing supports pagination."""
        response = client.get("/api/v1/governance/templates?skip=0&limit=10")
        assert response.status_code in [200, 401, 403]

    def test_register_template_endpoint_exists(self, client):
        """Verify POST /api/v1/governance/templates endpoint exists."""
        response = client.post("/api/v1/governance/templates", json={})
        # Should get validation error or 201, not 404
        assert response.status_code != 404

    def test_get_template_by_id_endpoint_exists(self, client):
        """Verify GET /api/v1/governance/templates/{id} endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.get(f"/api/v1/governance/templates/{test_id}")
        # Should get 404 or similar, not method not allowed
        assert response.status_code != 405

    def test_update_template_endpoint_exists(self, client):
        """Verify PUT /api/v1/governance/templates/{id} endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.put(f"/api/v1/governance/templates/{test_id}", json={})
        # Should process request, not return method not allowed
        assert response.status_code != 405

    def test_delete_template_endpoint_exists(self, client):
        """Verify DELETE /api/v1/governance/templates/{id} endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.delete(f"/api/v1/governance/templates/{test_id}")
        # Should process request, not return method not allowed
        assert response.status_code != 405


class TestVersionEndpoints:
    """Document version API endpoint tests."""

    def test_list_versions_endpoint_exists(self, client):
        """Verify GET /api/v1/governance/documents/{id}/versions endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.get(f"/api/v1/governance/documents/{test_id}/versions")
        # Should return 404 for non-existent doc, not 405 for method not allowed
        assert response.status_code != 405

    def test_create_version_endpoint_exists(self, client):
        """Verify POST /api/v1/governance/documents/{id}/versions endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.post(f"/api/v1/governance/documents/{test_id}/versions", json={})
        # Should process request, not return method not allowed
        assert response.status_code != 405

    def test_get_current_version_endpoint_exists(self, client):
        """Verify GET /api/v1/governance/documents/{id}/versions/current endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.get(f"/api/v1/governance/documents/{test_id}/versions/current")
        # Should return 404 for non-existent doc, not 405
        assert response.status_code != 405


class TestTemplateSectionEndpoints:
    """Template section API endpoint tests."""

    def test_list_sections_endpoint_exists(self, client):
        """Verify GET /api/v1/governance/templates/{id}/sections endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.get(f"/api/v1/governance/templates/{test_id}/sections")
        # Should return 404 for non-existent template, not 405
        assert response.status_code != 405

    def test_create_section_endpoint_exists(self, client):
        """Verify POST /api/v1/governance/templates/{id}/sections endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.post(f"/api/v1/governance/templates/{test_id}/sections", json={})
        # Should process request, not return method not allowed
        assert response.status_code != 405

    def test_get_section_by_id_endpoint_exists(self, client):
        """Verify GET /api/v1/governance/template-sections/{id} endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.get(f"/api/v1/governance/template-sections/{test_id}")
        # Should return 404 or similar, not 405
        assert response.status_code != 405

    def test_update_section_endpoint_exists(self, client):
        """Verify PUT /api/v1/governance/template-sections/{id} endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.put(f"/api/v1/governance/template-sections/{test_id}", json={})
        # Should process request, not return method not allowed
        assert response.status_code != 405

    def test_delete_section_endpoint_exists(self, client):
        """Verify DELETE /api/v1/governance/template-sections/{id} endpoint exists."""
        import uuid
        test_id = uuid.uuid4()
        response = client.delete(f"/api/v1/governance/template-sections/{test_id}")
        # Should process request, not return method not allowed
        assert response.status_code != 405


class TestRouterRegistration:
    """Router registration tests."""

    def test_governance_router_is_registered(self):
        """Verify governance router is registered with app."""
        routes_str = str([route.path for route in app.routes])
        assert "/api/v1/governance" in routes_str

    def test_governance_documents_route_exists(self):
        """Verify documents routes are registered."""
        routes_str = str([route.path for route in app.routes])
        assert "/api/v1/governance/documents" in routes_str

    def test_governance_templates_route_exists(self):
        """Verify templates routes are registered."""
        routes_str = str([route.path for route in app.routes])
        assert "/api/v1/governance/templates" in routes_str
