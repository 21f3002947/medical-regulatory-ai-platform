"""Smoke tests for health check and system availability."""

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    """Provide TestClient for API testing."""
    return TestClient(app)


class TestHealthCheck:
    """Health check endpoint tests."""

    def test_health_endpoint_returns_200(self, client):
        """Verify health check endpoint returns 200 OK."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_endpoint_response_structure(self, client):
        """Verify health check response has correct structure."""
        response = client.get("/health")
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"

    def test_health_endpoint_response_time(self, client):
        """Verify health check endpoint responds within acceptable time."""
        # Should respond in < 1 second
        response = client.get("/health")
        assert response.elapsed.total_seconds() < 1.0


class TestApplicationMetadata:
    """Application metadata tests."""

    def test_app_title_is_set(self):
        """Verify application title is configured."""
        assert app.title == "Medical Regulatory AI Platform"

    def test_app_version_is_set(self):
        """Verify application version is set."""
        assert app.version == "1.0.0"

    def test_app_description_is_set(self):
        """Verify application description is set."""
        assert len(app.description) > 0

    def test_swagger_ui_available(self, client):
        """Verify Swagger UI is accessible."""
        response = client.get("/docs")
        assert response.status_code == 200

    def test_openapi_schema_available(self, client):
        """Verify OpenAPI schema is available."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert "paths" in data
        assert "info" in data
