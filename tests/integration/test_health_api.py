"""
Integration tests for health check endpoints.
"""

from http import HTTPStatus


def test_health_check(client):
    """Test basic health check endpoint."""
    response = client.get("/api/v1/health")

    assert response.status_code == HTTPStatus.OK
    data = response.json
    assert data["success"] is True
    assert data["data"]["status"] == "healthy"


def test_detailed_health_check(client):
    """Test detailed health check endpoint."""
    response = client.get("/api/v1/health/detailed")

    assert response.status_code in [HTTPStatus.OK, HTTPStatus.SERVICE_UNAVAILABLE]
    data = response.json

    if response.status_code == HTTPStatus.OK:
        assert data["success"] is True
        assert "database" in data["data"]
        assert "cache" in data["data"]
