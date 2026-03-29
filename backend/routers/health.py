from fastapi import APIRouter
from sqlalchemy import text

from ..database import engine
from ..cache import r
from ..inference_client import ML_AVAILABLE


router = APIRouter()


@router.get("/health")
def health_check():
    status = {
        "api": "ok",
        "database": "unknown",
        "redis": "unknown",
        "ml_model": "mock" if not ML_AVAILABLE else "loaded"
    }

    # -----------------------------
    # DATABASE CHECK
    # -----------------------------
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        status["database"] = "ok"
    except Exception:
        status["database"] = "error"

    # -----------------------------
    # REDIS CHECK
    # -----------------------------
    if r is None:
        status["redis"] = "disabled"
    else:
        try:
            r.ping()
            status["redis"] = "ok"
        except Exception:
            status["redis"] = "error"

    return status
