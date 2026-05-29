import json
import os
from typing import Any

try:
    import redis
except Exception:
    redis = None


REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0").strip()
_redis_client = None


def get_redis() -> Any:
    """Return a working Redis client when available."""

    global _redis_client

    if redis is None or not REDIS_URL:
        return None

    if _redis_client is not None:
        try:
            _redis_client.ping()
            return _redis_client
        except Exception:
            _redis_client = None

    try:
        candidate = redis.Redis.from_url(
            REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
        )
        candidate.ping()
        _redis_client = candidate
        return _redis_client
    except Exception:
        _redis_client = None
        return None


def is_redis_available() -> bool:
    return get_redis() is not None


# -----------------------------
# GET CACHE (Single Prediction)
# -----------------------------
def get_cached(smiles: str) -> dict | None:
    """
    Check if SMILES result exists in Redis
    """

    client = get_redis()
    if client is None:
        return None

    key = f"smiles:{smiles}"

    data = client.get(key)

    if data:
        return json.loads(data)

    return None

# -----------------------------
# SET CACHE (Single Prediction)
# -----------------------------
def set_cached(smiles: str, result: dict, ttl: int = 86400):
    """
    Store prediction result in Redis
    """

    client = get_redis()
    if client is None:
        return

    key = f"smiles:{smiles}"

    client.setex(
        key,
        ttl,  # time to live
        json.dumps(result)
    )


# -----------------------------
# BATCH PROGRESS TRACKING
# -----------------------------
def set_batch_progress(job_id: str, completed: int, total: int):
    """
    Store batch progress for frontend polling
    """

    client = get_redis()
    if client is None:
        return

    key = f"batch:{job_id}:progress"

    client.setex(
        key,
        172800,  # 48 hours
        json.dumps({
            "completed": completed,
            "total": total
        })
    )


def get_batch_progress(job_id: str) -> dict | None:
    """
    Get batch progress
    """

    client = get_redis()
    if client is None:
        return None

    key = f"batch:{job_id}:progress"

    data = client.get(key)

    if data:
        return json.loads(data)

    return None
