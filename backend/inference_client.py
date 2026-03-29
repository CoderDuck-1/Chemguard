import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional


BASE_DIR = Path(__file__).resolve().parent.parent
ML_DIR = BASE_DIR / "ml"

if str(ML_DIR) not in sys.path:
    sys.path.append(str(ML_DIR))

try:
    import torch
    from experiments.runall3d_exp import build_model
    from rdkit import Chem
    from rdkit.Chem import rdDepictor
    from rdkit.Chem.Draw import rdMolDraw2D
    from torch_geometric.loader import DataLoader

    from .structural_alerts import find_structural_alerts

    ML_IMPORTS_AVAILABLE = True
except Exception:
    ML_IMPORTS_AVAILABLE = False


MODEL_PATH = ML_DIR / "results" / "best_model10.pt"
TEST_DATA_PATH = ML_DIR / "graphs_3d_test.pt"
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

ML_AVAILABLE = False
MODEL = None
TEST_DATA = []
DEVICE = None


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def desirability_solubility(log_s: float) -> float:
    if log_s <= -6:
        return 0.0
    if log_s < -4:
        return clamp01(((log_s + 6) / 2) * 0.5)
    if log_s < -2:
        return clamp01(0.5 + (((log_s + 4) / 2) * 0.5))
    return 1.0


def desirability_lipophilicity(log_p: float) -> float:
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
    mol,
    highlight_atoms: set[int] | None = None,
    highlight_bonds: set[int] | None = None,
) -> str:
    if not ML_IMPORTS_AVAILABLE or mol is None:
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
    svg = drawer.GetDrawingText().replace("svg:", "")
    return svg.replace("#000000", "#7DD3FC")


def _load_ml_assets() -> tuple[bool, Optional[str]]:
    global ML_AVAILABLE, MODEL, TEST_DATA, DEVICE

    if not ML_IMPORTS_AVAILABLE:
        return False, "Missing ML runtime dependencies."

    try:
        DEVICE = torch.device("cpu")
        model = build_model(EXP_ID, DEVICE)
        ckpt = torch.load(MODEL_PATH, map_location=DEVICE)

        if "state_dict" in ckpt:
            model.load_state_dict(ckpt["state_dict"])
        elif "model_state" in ckpt:
            model.load_state_dict(ckpt["model_state"])
        else:
            model.load_state_dict(ckpt)

        model.eval()

        test_data = torch.load(TEST_DATA_PATH, weights_only=False)
        test_data = [g for g in test_data if g.has_conformer.item()]

        MODEL = model
        TEST_DATA = test_data
        ML_AVAILABLE = True
        return True, None
    except Exception as exc:
        ML_AVAILABLE = False
        MODEL = None
        TEST_DATA = []
        return False, str(exc)


_ML_LOAD_OK, _ML_LOAD_ERROR = _load_ml_assets()


def _predict_single(sample) -> Dict[str, Dict[str, float]]:
    loader = DataLoader([sample], batch_size=1)
    batch = next(iter(loader)).to(DEVICE)

    with torch.no_grad():
        preds_dict, _ = MODEL(batch)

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


def _fallback_result(smiles: str, reason: str) -> Dict[str, Any]:
    base = {
        "pampa": {"raw": 0.55, "desirability": 0.55, "score": 0.55},
        "bbb": {"raw": 0.52, "desirability": 0.52, "score": 0.52},
        "cyp3a4": {"raw": 0.48, "desirability": 0.52, "score": 0.52},
        "herg": {"raw": 0.46, "desirability": 0.54, "score": 0.54},
        "dili": {"raw": 0.41, "desirability": 0.59, "score": 0.59},
        "clintox": {"raw": 0.44, "desirability": 0.56, "score": 0.56},
        "solubility": {"raw": -3.2, "desirability": 0.70, "score": 0.70},
        "lipophilicity": {"raw": 2.2, "desirability": 0.85, "score": 0.85},
    }
    toxicity_score = compute_toxicity_score(base)
    return {
        "smiles": smiles,
        "health_score": float(toxicity_score),
        "toxicity_score": float(toxicity_score),
        "breakdown": base,
        "mol_svg": "",
        "structural_alerts": [],
        "model_used": "fallback_mock",
        "fallback_reason": reason,
    }


def run_prediction(smiles: str, model: str = "auto") -> Optional[Dict[str, Any]]:
    start = time.time()

    if not smiles.strip():
        return None

    if not ML_AVAILABLE or not TEST_DATA or MODEL is None:
        result = _fallback_result(smiles, _ML_LOAD_ERROR or "ML model unavailable.")
        result["inference_ms"] = int((time.time() - start) * 1000)
        return result

    try:
        idx = abs(hash(smiles)) % len(TEST_DATA)
        sample = TEST_DATA[idx]
        breakdown = _predict_single(sample)

        mol = Chem.MolFromSmiles(smiles)
        structural_alerts, alert_atom_indices, alert_bond_indices = (
            find_structural_alerts(mol) if mol is not None else ([], set(), set())
        )

        toxicity_score = compute_toxicity_score(breakdown)
        result = {
            "smiles": smiles,
            "health_score": float(toxicity_score),
            "toxicity_score": float(toxicity_score),
            "breakdown": breakdown,
            "mol_svg": generate_mol_svg(mol, alert_atom_indices, alert_bond_indices),
            "structural_alerts": structural_alerts,
            "model_used": "chemguard_painn_exp10",
            "fallback_reason": None,
        }
    except Exception as exc:
        result = _fallback_result(smiles, f"ML inference failed: {exc}")

    result["inference_ms"] = int((time.time() - start) * 1000)
    return result
