"""
Pytest configuration and fixtures.
"""

import pytest
from app import create_app, db
from app.models import User, Item


@pytest.fixture
def app():
    """Create and configure test application."""
    app = create_app("testing")

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create test CLI runner."""
    return app.test_cli_runner()


@pytest.fixture
def auth_headers(client):
    """Create authenticated request headers."""
    # Create test user
    user = User(email="test@example.com", username="testuser")
    user.set_password("testpassword")

    with client.application.app_context():
        db.session.add(user)
        db.session.commit()

    # Login to get token
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "testpassword"},
    )

    token = response.json["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_user(app):
    """Create a test user."""
    user = User(email="user@example.com", username="testuser")
    user.set_password("password123")

    with app.app_context():
        db.session.add(user)
        db.session.commit()
        db.session.refresh(user)
        return user


@pytest.fixture
def test_item(app, test_user):
    """Create a test item."""
    item = Item(
        name="Test Item",
        description="Test description",
        price=99.99,
        user_id=test_user.id
    )

    with app.app_context():
        db.session.add(item)
        db.session.commit()
        db.session.refresh(item)
        return item
