import pytest
from fastapi.testclient import TestClient

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src"))

from main import app


@pytest.fixture
def client():
    """Create test client without database dependency."""
    return TestClient(app)


class TestBaseEndpoints:
    """Test base endpoints that don't require database."""

    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint returns expected response."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "FastAPI Cloud Run Template"
        assert data["status"] == "healthy"
        assert "env" in data
        assert "gcp_monitor" in data

    def test_health_check(self, client: TestClient):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_api_error_handling(self, client: TestClient):
        """Test custom exception handler."""
        response = client.get("/api-error")
        assert response.status_code == 422
