import json
from typing import Optional, Any

import redis

from app.config import settings

_redis_client: Optional[redis.Redis] = None


def get_redis() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


def cache_get(key: str) -> Optional[Any]:
    try:
        client = get_redis()
        value = client.get(key)
        return json.loads(value) if value else None
    except redis.exceptions.RedisError:
        # Cache is best-effort — never let a Redis outage break the request
        return None


def cache_set(key: str, value: Any, ttl_seconds: int = 60) -> None:
    try:
        client = get_redis()
        client.setex(key, ttl_seconds, json.dumps(value))
    except redis.exceptions.RedisError:
        pass


def cache_invalidate(key: str) -> None:
    try:
        get_redis().delete(key)
    except redis.exceptions.RedisError:
        pass
