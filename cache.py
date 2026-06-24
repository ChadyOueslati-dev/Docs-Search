import os
import json
import redis

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
SEARCH_CACHE_TTL = int(os.environ.get("SEARCH_CACHE_TTL", "3600"))

_client = None

def get_client() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.Redis.from_url(REDIS_URL, decode_responses=True, socket_connect_timeout=1)
    return _client

def cache_get(key: str):
    try:
        value = get_client().get(key)
    except redis.RedisError:
        return None
    return json.loads(value) if value else None

def cache_set(key: str, value, ttl: int = SEARCH_CACHE_TTL):
    try:
        get_client().set(key, json.dumps(value), ex=ttl)
    except redis.RedisError:
        pass

def cache_delete_prefix(prefix: str):
    try:
        client = get_client()
        keys = client.keys(f"{prefix}*")
        if keys:
            client.delete(*keys)
    except redis.RedisError:
        pass
