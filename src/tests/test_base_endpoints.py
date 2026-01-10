import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture
def client():
    """Create test client without database dependency."""
    return TestClient(app)


class TestBaseEndpoints:
    """Test base endpoints that don't require database."""

    def test_health_check(self, client: TestClient):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
