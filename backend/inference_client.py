import time
import random
from typing import Dict, Any, Optional

# TRY importing real ML (will fail for now — that's OK)
try:
    from ml.inference import run_inference
    ML_AVAILABLE = True
except Exception:
    ML_AVAILABLE = False


# -----------------------------
# MOCK GENERATOR (TEMPORARY)
# -----------------------------
def generate_mock_result(smiles: str) -> Dict[str, Any]:
    """
    Generates fake prediction for development
    """

    tasks = [
        "pampa", "bbb", "cyp3a4", "herg", "dili",
        "lipophilicity", "clintox",
        "tox21_sr_p53", "tox21_sr_mmp",
        "tox21_nr_ahr", "tox21_sr_are"
    ]

    breakdown = {}

    for task in tasks:
        score = round(random.uniform(0.5, 0.95), 3)

        breakdown[task] = {
            "score": score,
            "raw": score,
            "desirability": score
        }

    return {
        "smiles": smiles,
        "health_score": round(random.uniform(0.6, 0.9), 3),
        "breakdown": breakdown,
        "mol_svg": "<svg><!-- mock molecule --></svg>",
        "model_used": "mock_model",
        "fallback_reason": None,
        "inference_ms": random.randint(100, 500)
    }


# -----------------------------
# MAIN FUNCTION (USE THIS)
# -----------------------------
def run_prediction(smiles: str, model: str = "auto") -> Optional[Dict[str, Any]]:
    """
    Wrapper function used by backend
    """

    start = time.time()

    # -------------------------
    # USE REAL ML IF AVAILABLE
    # -------------------------
    if ML_AVAILABLE:
        try:
            result = run_inference(smiles, model)

            if result is None:
                return None

        except Exception:
            # fallback to mock if ML fails
            result = generate_mock_result(smiles)

    else:
        # ML not ready → use mock
        result = generate_mock_result(smiles)

    end = time.time()

    # ensure inference time exists
    result["inference_ms"] = int((end - start) * 1000)

    return result