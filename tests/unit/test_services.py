"""
Unit tests for service modules.
"""

import pytest
from unittest.mock import Mock, patch
from app.services.cache_service import CacheService


def test_cache_service_get_set(app):
    """Test cache service get and set operations."""
    with app.app_context():
        cache = CacheService()

        # Test set and get
        cache.set("test_key", {"value": "test"})
        result = cache.get("test_key")

        assert result is not None
        assert result["value"] == "test"


def test_cache_service_delete(app):
    """Test cache service delete operation."""
    with app.app_context():
        cache = CacheService()

        cache.set("test_key", {"value": "test"})
        assert cache.exists("test_key")

        cache.delete("test_key")
        assert not cache.exists("test_key")


def test_cache_service_pattern_delete(app):
    """Test cache service pattern-based delete."""
    with app.app_context():
        cache = CacheService()

        cache.set("user:1", {"id": 1})
        cache.set("user:2", {"id": 2})
        cache.set("item:1", {"id": 1})

        deleted_count = cache.delete_pattern("user:*")

        assert deleted_count == 2
        assert not cache.exists("user:1")
        assert not cache.exists("user:2")
        assert cache.exists("item:1")


def test_cache_service_increment(app):
    """Test cache service increment operation."""
    with app.app_context():
        cache = CacheService()

        cache.increment("counter")
        assert cache.redis.get("counter") == "1"

        cache.increment("counter", 5)
        assert cache.redis.get("counter") == "6"
