from sqlalchemy import Column, String, Float, Integer, DateTime, JSON, Text
from datetime import datetime

from .database import Base


# -----------------------------
# Prediction Table
# -----------------------------
class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(String, primary_key=True)

    smiles = Column(String, index=True)  # used for cache lookup

    health_score = Column(Float)

    # full API response (IMPORTANT)
    full_response = Column(JSON)

    model_used = Column(String)
    fallback_reason = Column(String, nullable=True)

    inference_ms = Column(Integer)

    created_at = Column(DateTime, default=datetime.utcnow)


# -----------------------------
# Batch Job Table
# -----------------------------
class BatchJob(Base):
    __tablename__ = "batch_jobs"

    id = Column(String, primary_key=True)

    status = Column(String, default="queued")  # queued | running | complete | failed

    total = Column(Integer)
    completed = Column(Integer, default=0)

    # store full results list
    results = Column(JSON, default=list)

    created_at = Column(DateTime, default=datetime.utcnow)


# -----------------------------
# Normalization Stats (future ML use)
# -----------------------------
class NormalizationStats(Base):
    __tablename__ = "normalization_stats"

    task = Column(String, primary_key=True)

    mean = Column(Float)
    std = Column(Float)