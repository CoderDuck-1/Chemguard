import asyncio
import time
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..schemas import PredictRequest, PredictResponse
from ..database import get_db
from ..models_db import Prediction
from ..cache import get_cached, set_cached
from ..inference_client import run_prediction


router = APIRouter()


@router.post("/predict", response_model=PredictResponse)
async def predict(request: PredictRequest, db: Session = Depends(get_db)):
    smiles = request.smiles.strip()

    if not smiles:
        raise HTTPException(status_code=400, detail="Invalid SMILES string")

    # -----------------------------
    # 1. CHECK REDIS CACHE
    # -----------------------------
    cached = get_cached(smiles)
    if cached:
        cached["cached"] = True
        return cached

    # -----------------------------
    # 2. CHECK DATABASE
    # -----------------------------
    existing = db.query(Prediction).filter(Prediction.smiles == smiles).first()

    if existing:
        result = existing.full_response
        result["cached"] = True

        # warm Redis
        set_cached(smiles, result)

        return result

    # -----------------------------
    # 3. RUN INFERENCE (NON-BLOCKING)
    # -----------------------------
    loop = asyncio.get_event_loop()

    result = await loop.run_in_executor(
        None,
        run_prediction,
        smiles,
        request.model
    )

    if result is None:
        raise HTTPException(status_code=400, detail="Invalid SMILES or inference failed")

    # -----------------------------
    # 4. ADD REQUIRED FIELDS
    # -----------------------------
    prediction_id = str(uuid4())

    result["id"] = prediction_id
    result["cached"] = False

    # -----------------------------
    # 5. STORE IN DATABASE
    # -----------------------------
    db_record = Prediction(
        id=prediction_id,
        smiles=smiles,
        health_score=result["health_score"],
        full_response=result,
        model_used=result["model_used"],
        fallback_reason=result.get("fallback_reason"),
        inference_ms=result["inference_ms"],
    )

    db.add(db_record)
    db.commit()

    # -----------------------------
    # 6. STORE IN REDIS
    # -----------------------------
    set_cached(smiles, result)

    return result