"""Pytest configuration and shared fixtures for smoke tests."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session")
def app():
    """Provide FastAPI app instance."""
    from main import app as fastapi_app
    return fastapi_app


@pytest.fixture(scope="function")
def client(app):
    """Provide TestClient for each test."""
    return TestClient(app)


def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "smoke: Smoke test endpoints"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests requiring database"
    )
