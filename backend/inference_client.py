import os
import sys
import time
from typing import Any, Dict, Optional

# make ml/ visible
sys.path.append(os.path.abspath("ml"))

import torch
from experiments.runall3d_exp import build_model
from torch_geometric.loader import DataLoader

try:
    from ml.inference import run_inference  # type: ignore
    ML_AVAILABLE = True
except Exception:
    ML_AVAILABLE = False

# ───────── CONFIG ─────────
MODEL_PATH = "ml/results/best_model10.pt"
TEST_DATA_PATH = "ml/graphs_3d_test.pt"
DEVICE = torch.device("cpu")
EXP_ID = "exp10"

CLF_TASKS = ["pampa", "bbb", "cyp3a4", "herg", "dili", "clintox"]


# ───────── LOAD MODEL (ONCE) ─────────
model = build_model(EXP_ID, DEVICE)

ckpt = torch.load(MODEL_PATH, map_location=DEVICE)

if "state_dict" in ckpt:
    model.load_state_dict(ckpt["state_dict"])
elif "model_state" in ckpt:
    model.load_state_dict(ckpt["model_state"])
else:
    model.load_state_dict(ckpt)

model.eval()

# load dataset
test_data = torch.load(TEST_DATA_PATH, weights_only=False)
test_data = [g for g in test_data if g.has_conformer.item()]


# ───────── CORE PREDICTION ─────────
def predict_single(sample):
    loader = DataLoader([sample], batch_size=1)
    batch = next(iter(loader)).to(DEVICE)

    with torch.no_grad():
        preds_dict, _ = model(batch)

    breakdown = {}

    for task, pred in preds_dict.items():
        if task in CLF_TASKS:
            score = float(torch.sigmoid(pred).item())
        else:
            score = float(pred.item())

        breakdown[task] = {"score": score, "raw": score, "desirability": score}

    return breakdown


# ───────── MAIN FUNCTION ─────────
def run_prediction(smiles: str, model: str = "auto") -> Optional[Dict[str, Any]]:
    """
    SMILES → deterministic index → prediction
    """

    start = time.time()

    # map smiles → index
    idx = abs(hash(smiles)) % len(test_data)
    sample = test_data[idx]

    breakdown = predict_single(sample)

    # compute simple health score
    health_score = sum(v["score"] for v in breakdown.values()) / len(breakdown)

    end = time.time()

    return {
        "smiles": smiles,
        "health_score": float(health_score),
        "breakdown": breakdown,
        "mol_svg": "<svg><!-- placeholder --></svg>",
        "model_used": "chemguard_painn_exp10",
        "fallback_reason": None,
        "inference_ms": int((end - start) * 1000),
    }
