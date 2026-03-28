"""
ChemGuard — models/heads.py

Key design decisions:
  - Separate clf/reg trunks: prevents clf tasks (6x) from dominating reg gradient
  - Adaptive per-task heads: head depth/width scaled to dataset size + task complexity
  - Task loss weights: inverse-dataset-size weighting so small tasks don't overfit
  - Label smoothing: prevents overconfident predictions on noisy small datasets
"""

from typing import Dict, List, Tuple

import torch
import torch.nn as nn

# ── Task registry ─────────────────────────────────────────────────────────────

TASK_CONFIG = {
    # name → (type, index)
    "pampa": ("clf", 0),
    "bbb": ("clf", 1),
    "cyp3a4": ("clf", 2),
    "herg": ("clf", 3),
    "dili": ("clf", 4),
    "clintox": ("clf", 5),
    "solubility": ("reg", 6),
    "lipophilicity": ("reg", 7),
}

CLF_TASKS = [t for t, (typ, _) in TASK_CONFIG.items() if typ == "clf"]
REG_TASKS = [t for t, (typ, _) in TASK_CONFIG.items() if typ == "reg"]

# Per-task loss weights — inverse dataset size, regression already upweighted
# clf: clintox~1500, dili~2000, pampa/bbb~5k, cyp3a4/herg~10k+
# reg: both ~4k but upweighted to counteract 6:2 clf:reg imbalance
TASK_WEIGHTS = {
    "pampa": 1.0,
    "bbb": 1.0,
    "cyp3a4": 1.2,
    "herg": 1.2,
    "dili": 0.6,
    "clintox": 0.3,
    "solubility": 2.5,
    "lipophilicity": 2.5,
}

# Per-task head config — depth/width matched to dataset size + task complexity
# Small datasets (clintox, dili): shallow to avoid overfitting
# Large + complex (cyp3a4, herg, reg): deep + wide
TASK_HEAD_CONFIG = {
    "pampa": {"layers": 2, "width": 128},
    "bbb": {"layers": 2, "width": 128},
    "cyp3a4": {"layers": 3, "width": 256},
    "herg": {"layers": 3, "width": 256},
    "dili": {"layers": 2, "width": 128},
    "clintox": {"layers": 1, "width": 64},
    "solubility": {"layers": 3, "width": 256},
    "lipophilicity": {"layers": 3, "width": 256},
}


# ── Adaptive task head ────────────────────────────────────────────────────────


def _build_task_head(
    in_dim: int, task_name: str, dropout: float = 0.1
) -> nn.Sequential:
    """Build a task-specific MLP head with depth/width from TASK_HEAD_CONFIG."""
    cfg = TASK_HEAD_CONFIG[task_name]
    width = cfg["width"]
    layers = cfg["layers"]

    if layers == 1:
        return nn.Sequential(
            nn.LayerNorm(in_dim),
            nn.Linear(in_dim, width),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(width, 1),
        )
    elif layers == 2:
        return nn.Sequential(
            nn.LayerNorm(in_dim),
            nn.Linear(in_dim, width),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(width, width // 2),
            nn.SiLU(),
            nn.Linear(width // 2, 1),
        )
    else:  # layers == 3
        return nn.Sequential(
            nn.LayerNorm(in_dim),
            nn.Linear(in_dim, width),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(width, width),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(width, width // 2),
            nn.SiLU(),
            nn.Linear(width // 2, 1),
        )


# ── Main heads module ─────────────────────────────────────────────────────────


class ChemGuardHeads(nn.Module):
    def __init__(self, in_dim: int = 256, hidden_dim: int = 128, dropout: float = 0.1):
        super().__init__()

        # Separate shared trunks — clf and reg have different inductive biases
        self.clf_trunk = nn.Sequential(
            nn.LayerNorm(in_dim),
            nn.Linear(in_dim, hidden_dim * 2),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.SiLU(),
            nn.LayerNorm(hidden_dim),
        )

        # Reg trunk: wider + deeper — continuous properties need more capacity
        self.reg_trunk = nn.Sequential(
            nn.LayerNorm(in_dim),
            nn.Linear(in_dim, hidden_dim * 3),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim * 3, hidden_dim * 2),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.SiLU(),
            nn.LayerNorm(hidden_dim),
        )

        # Adaptive per-task heads
        self.heads = nn.ModuleDict(
            {name: _build_task_head(hidden_dim, name, dropout) for name in TASK_CONFIG}
        )

    def forward(self, emb: torch.Tensor) -> Tuple[Dict, torch.Tensor]:
        emb = torch.nan_to_num(emb, nan=0.0, posinf=5.0, neginf=-5.0)

        clf_shared = self.clf_trunk(emb)
        reg_shared = self.reg_trunk(emb)

        preds_dict = {}
        for name, head in self.heads.items():
            task_type = TASK_CONFIG[name][0]
            shared = clf_shared if task_type == "clf" else reg_shared
            logit = head(shared)
            logit = torch.nan_to_num(logit, nan=0.0, posinf=5.0, neginf=-5.0)
            logit = torch.clamp(logit, -20.0, 20.0)
            preds_dict[name] = logit

        stacked = torch.cat([preds_dict[n] for n in self.heads.keys()], dim=-1)
        return preds_dict, stacked


# ── Loss with task weights + label smoothing ──────────────────────────────────


def compute_masked_loss(
    preds_dict: Dict,
    y: torch.Tensor,
    mask: torch.Tensor,
    task_names: list,
    label_smoothing: float = 0.05,
) -> torch.Tensor:
    """
    Masked multi-task loss with:
      - Per-task weights (TASK_WEIGHTS) — inverse dataset size
      - Regression upweighting (already in TASK_WEIGHTS)
      - Label smoothing for clf — reduces overconfidence on noisy labels
        target ∈ {0,1} → {smoothing/2, 1 - smoothing/2}
    """
    mse = nn.MSELoss(reduction="mean")
    total_loss = torch.tensor(0.0, device=y.device)
    n_active = 0

    for i, task_name in enumerate(task_names):
        task_mask = mask[:, i]
        if task_mask.sum() == 0:
            continue

        pred = preds_dict[task_name].squeeze(-1)[task_mask]
        target = y[:, i][task_mask]
        pred = torch.nan_to_num(pred, nan=0.0, posinf=5.0, neginf=-5.0)
        target = torch.nan_to_num(target, nan=0.0)

        task_type = TASK_CONFIG[task_name][0]
        weight = TASK_WEIGHTS.get(task_name, 1.0)

        if task_type == "clf":
            # Label smoothing: 0→0.025, 1→0.975
            smooth_target = target * (1 - label_smoothing) + label_smoothing / 2
            loss = nn.functional.binary_cross_entropy_with_logits(
                pred, smooth_target, reduction="mean"
            )
        else:
            loss = mse(pred, target) * 3.0  # base regression upweight

        loss = loss * weight

        if torch.isnan(loss) or torch.isinf(loss):
            continue

        total_loss = total_loss + loss
        n_active += 1

    return total_loss / max(n_active, 1)
