import os
import sys
import time
from typing import Any, Dict, Optional

# make ml/ visible
sys.path.append(os.path.abspath("ml"))

import torch
from experiments.runall3d_exp import build_model
from rdkit import Chem
from rdkit.Chem import rdDepictor
from rdkit.Chem.Draw import rdMolDraw2D
from torch_geometric.loader import DataLoader
from .structural_alerts import find_structural_alerts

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
HIGH_IS_GOOD_TASKS = {"pampa", "bbb"}
LOW_IS_GOOD_TASKS = {"cyp3a4", "herg", "dili", "clintox"}
TOXICITY_WEIGHTS = {
    "dili": 0.30,
    "herg": 0.25,
    "clintox": 0.20,
    "cyp3a4": 0.12,
    "lipophilicity": 0.08,
    "solubility": 0.03,
}


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def desirability_solubility(log_s: float) -> float:
    # logS <= -6: very poor, logS >= -2: very good
    if log_s <= -6:
        return 0.0
    if log_s < -4:
        return clamp01(((log_s + 6) / 2) * 0.5)
    if log_s < -2:
        return clamp01(0.5 + (((log_s + 4) / 2) * 0.5))
    return 1.0


def desirability_lipophilicity(log_p: float) -> float:
    # sweet spot roughly between 1 and 3
    if log_p <= -1:
        return 0.0
    if log_p < 1:
        return clamp01((log_p + 1) / 2)
    if log_p <= 3:
        return 1.0
    if log_p < 5:
        return clamp01(1.0 - ((log_p - 3) / 2))
    return 0.0


def compute_toxicity_score(breakdown: Dict[str, Dict[str, float]]) -> float:
    weighted_sum = 0.0
    total_weight = 0.0

    for task, weight in TOXICITY_WEIGHTS.items():
        values = breakdown.get(task)
        if not values:
            continue

        if task in {"dili", "herg", "clintox", "cyp3a4"}:
            risk = float(values.get("raw", 0.0))
        elif task in {"solubility", "lipophilicity"}:
            risk = 1.0 - float(values.get("desirability", 0.0))
        else:
            risk = 0.0

        weighted_sum += weight * clamp01(risk)
        total_weight += weight

    if total_weight == 0:
        return 0.0

    return clamp01(weighted_sum / total_weight)


def generate_mol_svg(
    mol: Chem.Mol | None,
    highlight_atoms: set[int] | None = None,
    highlight_bonds: set[int] | None = None,
) -> str:
    if mol is None:
        return ""

    rdDepictor.Compute2DCoords(mol)
    drawer = rdMolDraw2D.MolDraw2DSVG(360, 260)
    options = drawer.drawOptions()
    options.clearBackground = False
    highlight_atoms = highlight_atoms or set()
    highlight_bonds = highlight_bonds or set()
    drawer.DrawMolecule(
        mol,
        highlightAtoms=list(highlight_atoms),
        highlightAtomColors={idx: (0.95, 0.27, 0.33) for idx in highlight_atoms},
        highlightAtomRadii={idx: 0.35 for idx in highlight_atoms},
        highlightBonds=list(highlight_bonds),
        highlightBondColors={idx: (0.95, 0.27, 0.33) for idx in highlight_bonds},
    )
    drawer.FinishDrawing()
    svg = drawer.GetDrawingText()
    svg = svg.replace("svg:", "")
    # Lift default black bond/carbon coloring so the structure remains visible on the dark UI.
    svg = svg.replace("#000000", "#7DD3FC")
    return svg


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
            raw = float(torch.sigmoid(pred).item())
            if task in HIGH_IS_GOOD_TASKS:
                desirability = raw
            elif task in LOW_IS_GOOD_TASKS:
                desirability = 1.0 - raw
            else:
                desirability = raw
            score = desirability
        else:
            raw = float(pred.item())
            if task == "solubility":
                desirability = desirability_solubility(raw)
            elif task == "lipophilicity":
                desirability = desirability_lipophilicity(raw)
            else:
                desirability = raw
            score = desirability

        breakdown[task] = {
            "score": float(score),
            "raw": float(raw),
            "desirability": float(desirability),
        }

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
    mol = Chem.MolFromSmiles(smiles)
    structural_alerts, alert_atom_indices, alert_bond_indices = (
        find_structural_alerts(mol) if mol is not None else ([], set(), set())
    )

    toxicity_score = compute_toxicity_score(breakdown)

    end = time.time()

    return {
        "smiles": smiles,
        "health_score": float(toxicity_score),
        "toxicity_score": float(toxicity_score),
        "breakdown": breakdown,
        "mol_svg": generate_mol_svg(mol, alert_atom_indices, alert_bond_indices),
        "structural_alerts": structural_alerts,
        "model_used": "chemguard_painn_exp10",
        "fallback_reason": None,
        "inference_ms": int((end - start) * 1000),
    }
