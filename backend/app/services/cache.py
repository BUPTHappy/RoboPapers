from __future__ import annotations

import json
from typing import Any

import redis

from app.config import settings

CACHE_KEYS = {
    "today": "papers:today",
    "paper": "papers:{id}",
    "archive_page": "papers:page:{n}:{tag}",
    "tags": "tags:all",
}

_redis_client: redis.Redis | None = None


def _client() -> redis.Redis | None:
    global _redis_client
    if _redis_client is not None:
        return _redis_client
    try:
        _redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
        _redis_client.ping()
        return _redis_client
    except Exception:
        _redis_client = None
        return None


def cache_get_json(key: str) -> Any | None:
    client = _client()
    if not client:
        return None
    try:
        raw = client.get(key)
        return json.loads(raw) if raw else None
    except Exception:
        return None


def cache_set_json(key: str, value: Any, ttl_sec: int) -> None:
    client = _client()
    if not client:
        return
    try:
        client.set(key, json.dumps(value, ensure_ascii=False), ex=ttl_sec)
    except Exception:
        return


def cache_delete_prefix(prefix: str) -> None:
    client = _client()
    if not client:
        return
    try:
        for key in client.scan_iter(match=f"{prefix}*"):
            client.delete(key)
    except Exception:
        return

