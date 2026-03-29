from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime


# -----------------------------
# Request Models
# -----------------------------
class PredictRequest(BaseModel):
    smiles: str = Field(..., example="CCO")
    model: str = "auto"


class BatchRequest(BaseModel):
    smiles_list: List[str]


# -----------------------------
# Property Score
# -----------------------------
class PropertyScore(BaseModel):
    score: float
    raw: float
    desirability: float


class StructuralAlert(BaseModel):
    name: str
    risk_type: str
    linked_endpoints: List[str]
    severity: str
    explanation: str
    atom_indices: List[int]


# -----------------------------
# Prediction Response
# -----------------------------
class PredictResponse(BaseModel):
    id: str
    smiles: str

    health_score: float
    toxicity_score: float

    # supports dynamic tasks (8 + tox21)
    breakdown: Dict[str, PropertyScore]

    mol_svg: str
    structural_alerts: List[StructuralAlert] = []

    model_used: str
    fallback_reason: Optional[str] = None

    cached: bool
    inference_ms: int


# -----------------------------
# Batch
# -----------------------------
class BatchResponse(BaseModel):
    job_id: str
    total: int
    status: str


class BatchStatusResponse(BaseModel):
    job_id: str
    status: str
    total: int
    completed: int
    results: Optional[List[Dict[str, Any]]] = None
    # NOTE: storing raw JSON for flexibility


# -----------------------------
# History
# -----------------------------
class HistoryItem(BaseModel):
    id: str
    smiles: str
    health_score: float
    toxicity_score: Optional[float] = None
    created_at: datetime


class HistoryResponse(BaseModel):
    items: List[HistoryItem]


# -----------------------------
# Health (stub for now)
# -----------------------------
class HealthResponse(BaseModel):
    status: str
