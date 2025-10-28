"""
Redis caching service module.

Provides a centralized caching service using Redis with
JSON serialization and pattern-based cache invalidation.
"""

import json
from typing import Any, Optional

from flask import current_app
from redis import Redis


class CacheService:
    """Redis caching service for application-wide caching."""

    def __init__(self):
        """Initialize cache service with Redis connection from current app."""
        self.redis: Redis = current_app.redis
        self.default_ttl: int = current_app.config.get("CACHE_TTL", 300)

    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value if exists, None otherwise
        """
        try:
            value = self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            current_app.logger.error(f"Cache get error for key {key}: {str(e)}")
            return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """
        Set value in cache with optional TTL.

        Args:
            key: Cache key
            value: Value to cache (must be JSON serializable)
            ttl: Time to live in seconds (uses default if not specified)

        Returns:
            True if successful, False otherwise
        """
        try:
            ttl = ttl or self.default_ttl
            serialized_value = json.dumps(value)
            self.redis.setex(key, ttl, serialized_value)
            return True
        except Exception as e:
            current_app.logger.error(f"Cache set error for key {key}: {str(e)}")
            return False

    def delete(self, key: str) -> bool:
        """
        Delete value from cache.

        Args:
            key: Cache key

        Returns:
            True if successful, False otherwise
        """
        try:
            self.redis.delete(key)
            return True
        except Exception as e:
            current_app.logger.error(f"Cache delete error for key {key}: {str(e)}")
            return False

    def delete_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching a pattern.

        Args:
            pattern: Pattern to match (e.g., "user:*")

        Returns:
            Number of keys deleted
        """
        try:
            keys = self.redis.keys(pattern)
            if keys:
                return self.redis.delete(*keys)
            return 0
        except Exception as e:
            current_app.logger.error(f"Cache delete pattern error for {pattern}: {str(e)}")
            return 0

    def exists(self, key: str) -> bool:
        """
        Check if key exists in cache.

        Args:
            key: Cache key

        Returns:
            True if key exists, False otherwise
        """
        try:
            return bool(self.redis.exists(key))
        except Exception as e:
            current_app.logger.error(f"Cache exists error for key {key}: {str(e)}")
            return False

    def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """
        Increment a counter in cache.

        Args:
            key: Cache key
            amount: Amount to increment by

        Returns:
            New value after increment, None on error
        """
        try:
            return self.redis.incrby(key, amount)
        except Exception as e:
            current_app.logger.error(f"Cache increment error for key {key}: {str(e)}")
            return None

    def expire(self, key: str, ttl: int) -> bool:
        """
        Set expiration on an existing key.

        Args:
            key: Cache key
            ttl: Time to live in seconds

        Returns:
            True if successful, False otherwise
        """
        try:
            return bool(self.redis.expire(key, ttl))
        except Exception as e:
            current_app.logger.error(f"Cache expire error for key {key}: {str(e)}")
            return False

    def flush_all(self) -> bool:
        """
        Flush all keys from cache (use with caution).

        Returns:
            True if successful, False otherwise
        """
        try:
            self.redis.flushdb()
            return True
        except Exception as e:
            current_app.logger.error(f"Cache flush all error: {str(e)}")
            return False
