import os
import json

try:
    import redis
except Exception:
    redis = None


# -----------------------------
# CONNECT TO REDIS
# -----------------------------
REDIS_URL = os.getenv("REDIS_URL", "").strip()
_redis_client = None

if redis is not None and REDIS_URL:
    try:
        _redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)
        _redis_client.ping()
    except Exception:
        _redis_client = None

r = _redis_client


# -----------------------------
# GET CACHE (Single Prediction)
# -----------------------------
def get_cached(smiles: str) -> dict | None:
    """
    Check if SMILES result exists in Redis
    """

    if r is None:
        return None

    key = f"smiles:{smiles}"

    data = r.get(key)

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

    if r is None:
        return

    key = f"smiles:{smiles}"

    r.setex(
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

    if r is None:
        return

    key = f"batch:{job_id}:progress"

    r.setex(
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

    if r is None:
        return None

    key = f"batch:{job_id}:progress"

    data = r.get(key)

    if data:
        return json.loads(data)

    return None
