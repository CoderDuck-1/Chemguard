from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models_db import Prediction


router = APIRouter()


# -----------------------------
# GET ALL HISTORY (PAGINATED)
# -----------------------------
@router.get("/history")
def get_history(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    records = (
        db.query(Prediction)
        .order_by(Prediction.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return [
        {
            "id": r.id,
            "smiles": r.smiles,
            "health_score": r.health_score,
            "toxicity_score": r.full_response.get("toxicity_score", r.health_score),
            "model_used": r.model_used,
            "created_at": r.created_at
        }
        for r in records
    ]


# -----------------------------
# GET SINGLE RECORD
# -----------------------------
@router.get("/history/{prediction_id}")
def get_prediction(prediction_id: str, db: Session = Depends(get_db)):
    record = db.query(Prediction).filter(Prediction.id == prediction_id).first()

    if not record:
        raise HTTPException(status_code=404, detail="Prediction not found")

    return record.full_response
