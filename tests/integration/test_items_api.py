"""
Integration tests for items API endpoints.
"""

import pytest
from http import HTTPStatus


def test_create_item(client, auth_headers):
    """Test creating a new item."""
    response = client.post(
        "/api/v1/items",
        headers=auth_headers,
        json={
            "name": "New Item",
            "description": "Item description",
            "price": 49.99
        }
    )

    assert response.status_code == HTTPStatus.CREATED
    data = response.json
    assert data["success"] is True
    assert data["data"]["name"] == "New Item"
    assert data["data"]["price"] == 49.99


def test_get_items(client, auth_headers, test_item):
    """Test getting paginated list of items."""
    response = client.get("/api/v1/items", headers=auth_headers)

    assert response.status_code == HTTPStatus.OK
    data = response.json
    assert data["success"] is True
    assert "pagination" in data


def test_get_item_by_id(client, auth_headers, test_item):
    """Test getting a specific item by ID."""
    response = client.get(
        f"/api/v1/items/{test_item.id}",
        headers=auth_headers
    )

    assert response.status_code == HTTPStatus.OK
    data = response.json
    assert data["success"] is True
    assert data["data"]["id"] == test_item.id
    assert data["data"]["name"] == test_item.name


def test_update_item(client, auth_headers, test_item):
    """Test updating an item."""
    response = client.put(
        f"/api/v1/items/{test_item.id}",
        headers=auth_headers,
        json={
            "name": "Updated Item",
            "price": 149.99
        }
    )

    assert response.status_code == HTTPStatus.OK
    data = response.json
    assert data["success"] is True
    assert data["data"]["name"] == "Updated Item"
    assert data["data"]["price"] == 149.99


def test_delete_item(client, auth_headers, test_item):
    """Test deleting an item."""
    response = client.delete(
        f"/api/v1/items/{test_item.id}",
        headers=auth_headers
    )

    assert response.status_code == HTTPStatus.NO_CONTENT


def test_get_nonexistent_item(client, auth_headers):
    """Test getting a non-existent item."""
    response = client.get("/api/v1/items/99999", headers=auth_headers)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json["success"] is False
