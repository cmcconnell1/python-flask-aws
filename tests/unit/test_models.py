"""
Unit tests for database models.
"""

import pytest
from app import db
from app.models import User, Item


def test_user_password_hashing(app):
    """Test user password hashing and verification."""
    with app.app_context():
        user = User(email="test@example.com", username="testuser")
        user.set_password("password123")

        assert user.password_hash is not None
        assert user.password_hash != "password123"
        assert user.check_password("password123")
        assert not user.check_password("wrongpassword")


def test_user_to_dict(app):
    """Test user serialization to dictionary."""
    with app.app_context():
        user = User(email="test@example.com", username="testuser")
        user.set_password("password123")
        db.session.add(user)
        db.session.commit()

        user_dict = user.to_dict()

        assert user_dict["email"] == "test@example.com"
        assert user_dict["username"] == "testuser"
        assert "password_hash" not in user_dict
        assert "created_at" in user_dict
        assert "updated_at" in user_dict


def test_item_creation(app, test_user):
    """Test item creation."""
    with app.app_context():
        item = Item(
            name="Test Item",
            description="Test description",
            price=99.99,
            user_id=test_user.id
        )
        db.session.add(item)
        db.session.commit()

        assert item.id is not None
        assert item.name == "Test Item"
        assert item.price == 99.99
        assert item.user_id == test_user.id


def test_item_to_dict(app, test_user):
    """Test item serialization to dictionary."""
    with app.app_context():
        item = Item(
            name="Test Item",
            description="Test description",
            price=99.99,
            user_id=test_user.id
        )
        db.session.add(item)
        db.session.commit()

        item_dict = item.to_dict()

        assert item_dict["name"] == "Test Item"
        assert item_dict["description"] == "Test description"
        assert item_dict["price"] == 99.99
        assert item_dict["user_id"] == test_user.id
        assert "created_at" in item_dict
        assert "updated_at" in item_dict


def test_user_item_relationship(app):
    """Test relationship between user and items."""
    with app.app_context():
        user = User(email="test@example.com", username="testuser")
        user.set_password("password123")
        db.session.add(user)
        db.session.commit()

        item1 = Item(name="Item 1", price=10.0, user_id=user.id)
        item2 = Item(name="Item 2", price=20.0, user_id=user.id)

        db.session.add_all([item1, item2])
        db.session.commit()

        assert len(user.items) == 2
        assert item1 in user.items
        assert item2 in user.items
