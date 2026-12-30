from functools import lru_cache
import hashlib
import json
import logging
from typing import Any

import redis
from redis.exceptions import RedisError

from src.config import REDIS_URL

logger = logging.getLogger(__name__)

CACHE_TTL_SECONDS = 300
GLOBAL_VERSION_KEY = "jmi:cache_version"
USER_VERSION_PREFIX = "jmi:user_version:"
SOCKET_TIMEOUT_SECONDS = 2


@lru_cache(maxsize=1)
def get_redis_client() -> Any | None:
    """Return a shared Redis TCP client when REDIS_URL is configured, else None."""
    if not REDIS_URL:
        return None
    try:
        return redis.Redis.from_url(
            REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=SOCKET_TIMEOUT_SECONDS,
            socket_timeout=SOCKET_TIMEOUT_SECONDS,
        )
    except (RedisError, ValueError):
        logger.warning("Redis client initialisation failed; running without cache.")
        return None


def cache_health_status() -> str:
    """Return 'ok', 'disabled', or 'error' without crashing or leaking REDIS_URL."""
    client = get_redis_client()
    if client is None:
        return "disabled"
    try:
        return "ok" if client.ping() else "error"
    except RedisError:
        logger.warning("Redis ping failed during health check.")
        return "error"


def _read_version(client: Any, key: str) -> int:
    raw = client.get(key)
    if raw is None:
        return 0
    try:
        return int(raw)
    except (ValueError, TypeError):
        return 0


def _hash_params(params: dict[str, Any]) -> str:
    canonical = json.dumps(params, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:20]


def make_search_cache_key(global_version: int, params: dict[str, Any]) -> str:
    return f"jmi:v{global_version}:search:{_hash_params(params)}"


def make_match_cache_key(
    global_version: int,
    user_id: int,
    user_version: int,
    params: dict[str, Any],
) -> str:
    return f"jmi:v{global_version}:u{user_id}:uv{user_version}:match:{_hash_params(params)}"


def get_search_cache_key(params: dict[str, Any]) -> str | None:
    client = get_redis_client()
    if client is None:
        return None
    try:
        global_ver = _read_version(client, GLOBAL_VERSION_KEY)
        return make_search_cache_key(global_ver, params)
    except RedisError:
        logger.warning("Redis unavailable while reading cache version; bypassing cache.")
        return None


def get_match_cache_key(user_id: int, params: dict[str, Any]) -> str | None:
    client = get_redis_client()
    if client is None:
        return None
    try:
        global_ver = _read_version(client, GLOBAL_VERSION_KEY)
        user_ver = _read_version(client, f"{USER_VERSION_PREFIX}{user_id}")
        return make_match_cache_key(global_ver, user_id, user_ver, params)
    except RedisError:
        logger.warning("Redis unavailable while reading user cache version; bypassing cache.")
        return None


def get_cached_json(key: str | None) -> tuple[bool, Any]:
    """Return (hit, decoded_value) from Redis, or (False, None) on miss/error."""
    if not key:
        return False, None
    client = get_redis_client()
    if client is None:
        return False, None
    try:
        raw = client.get(key)
        if raw is None:
            return False, None
        return True, json.loads(raw)
    except (RedisError, json.JSONDecodeError):
        logger.warning("Redis read failed; falling back to database.")
        return False, None


def set_cached_json(key: str | None, value: Any, ttl: int = CACHE_TTL_SECONDS) -> bool:
    """Store JSON-serialisable payload in Redis with TTL."""
    if not key:
        return False
    client = get_redis_client()
    if client is None:
        return False
    try:
        client.setex(key, ttl, json.dumps(value))
        return True
    except (RedisError, TypeError, ValueError):
        logger.warning("Redis write failed; continuing without caching.")
        return False


def bump_cache_version() -> bool:
    """Invalidate all cached /search and /match responses after an ingestion run."""
    client = get_redis_client()
    if client is None:
        return False
    try:
        client.incr(GLOBAL_VERSION_KEY)
        return True
    except RedisError:
        logger.warning("Redis global cache version bump failed.")
        return False


def bump_user_cache_version(user_id: int) -> bool:
    """Invalidate one user's cached /match responses after resume upload/delete."""
    client = get_redis_client()
    if client is None:
        return False
    try:
        client.incr(f"{USER_VERSION_PREFIX}{user_id}")
        return True
    except RedisError:
        logger.warning("Redis user cache version bump failed.")
        return False
