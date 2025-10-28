"""
Integration tests for authentication API endpoints.
"""

import pytest
from http import HTTPStatus


def test_register_user(client):
    """Test user registration endpoint."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newuser@example.com",
            "username": "newuser",
            "password": "password123"
        }
    )

    assert response.status_code == HTTPStatus.CREATED
    data = response.json
    assert data["success"] is True
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]
    assert data["data"]["user"]["email"] == "newuser@example.com"


def test_register_duplicate_email(client, test_user):
    """Test registration with duplicate email."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "user@example.com",
            "username": "differentuser",
            "password": "password123"
        }
    )

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json["success"] is False


def test_login_success(client, test_user):
    """Test successful login."""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "user@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == HTTPStatus.OK
    data = response.json
    assert data["success"] is True
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]


def test_login_invalid_credentials(client, test_user):
    """Test login with invalid credentials."""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "user@example.com",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json["success"] is False


def test_get_current_user(client, auth_headers):
    """Test getting current user profile."""
    response = client.get("/api/v1/users/me", headers=auth_headers)

    assert response.status_code == HTTPStatus.OK
    data = response.json
    assert data["success"] is True
    assert data["data"]["email"] == "test@example.com"


def test_get_current_user_unauthorized(client):
    """Test getting current user without authentication."""
    response = client.get("/api/v1/users/me")

    assert response.status_code == HTTPStatus.UNAUTHORIZED
