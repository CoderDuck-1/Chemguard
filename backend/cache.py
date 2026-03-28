import os
import json
import redis


# -----------------------------
# CONNECT TO REDIS
# -----------------------------
REDIS_URL = os.getenv("REDIS_URL")

if not REDIS_URL:
    raise ValueError("REDIS_URL not set in environment")

r = redis.Redis.from_url(REDIS_URL, decode_responses=True)


# -----------------------------
# GET CACHE (Single Prediction)
# -----------------------------
def get_cached(smiles: str) -> dict | None:
    """
    Check if SMILES result exists in Redis
    """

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

    key = f"batch:{job_id}:progress"

    data = r.get(key)

    if data:
        return json.loads(data)

    return None