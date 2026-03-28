import numpy as np
import torch
from experiments.runall3d_exp import build_model
from sklearn.metrics import roc_auc_score
from torch_geometric.loader import DataLoader

# ───────── CONFIG ─────────
MODEL_PATH = "results/best_model10.pt"
TEST_DATA_PATH = "graphs_3d_test.pt"
DEVICE = torch.device("cpu")
EXP_ID = "exp10"

TASK_NAMES = [
    "pampa",
    "bbb",
    "cyp3a4",
    "herg",
    "dili",
    "clintox",
    "solubility",
    "lipophilicity",
]
CLF_TASKS = ["pampa", "bbb", "cyp3a4", "herg", "dili", "clintox"]
REG_TASKS = ["solubility", "lipophilicity"]


# ───────── LOAD MODEL ─────────
model = build_model(EXP_ID, DEVICE)
ckpt = torch.load(MODEL_PATH, map_location=DEVICE)

if "state_dict" in ckpt:
    model.load_state_dict(ckpt["state_dict"])
elif "model_state" in ckpt:
    model.load_state_dict(ckpt["model_state"])
else:
    model.load_state_dict(ckpt)

model.eval()
print("✅ Model loaded")


# ───────── LOAD DATA ─────────
test_data = torch.load(TEST_DATA_PATH, weights_only=False)
test_data = [g for g in test_data if g.has_conformer.item()]

loader = DataLoader(test_data, batch_size=32, shuffle=False)
print(f"Samples: {len(test_data)}")


# ───────── EVALUATION ─────────
all_preds = {t: [] for t in TASK_NAMES}
all_true = {t: [] for t in TASK_NAMES}

with torch.no_grad():
    for batch in loader:
        batch = batch.to(DEVICE)
        preds_dict, _ = model(batch)

        y = batch.y.view(-1, len(TASK_NAMES))
        mask = batch.mask.view(-1, len(TASK_NAMES))

        for i, task in enumerate(TASK_NAMES):
            m = mask[:, i]
            if m.sum() == 0:
                continue

            pred = preds_dict[task].squeeze(-1)[m].cpu()
            true = y[:, i][m].cpu()

            all_preds[task].append(pred)
            all_true[task].append(true)


print("\n=== METRICS ===")

# ── AUROC (FIXED)
aurocs = []

for task in CLF_TASKS:
    if not all_preds[task]:
        continue

    p = torch.cat(all_preds[task])
    probs = torch.sigmoid(p).numpy()
    t = torch.cat(all_true[task]).numpy()

    # keep only valid binary labels
    valid_mask = (t == 0) | (t == 1)
    probs = probs[valid_mask]
    t = t[valid_mask]

    if len(np.unique(t)) < 2:
        print(f"{task}: skipped (not enough class variation)")
        continue

    try:
        auc = roc_auc_score(t, probs)
        aurocs.append(auc)
        print(f"{task}: AUROC = {auc:.4f}")
    except Exception as e:
        print(f"{task}: skipped ({e})")

print(f"\nMean AUROC: {np.mean(aurocs):.4f}")


# ── RMSE
rmses = []

for task in REG_TASKS:
    if not all_preds[task]:
        continue

    p = torch.cat(all_preds[task]).numpy()
    t = torch.cat(all_true[task]).numpy()

    rmse = np.sqrt(np.mean((p - t) ** 2))
    rmses.append(rmse)
    print(f"{task}: RMSE = {rmse:.4f}")

print(f"\nMean RMSE: {np.mean(rmses):.4f}")


# ───────── SINGLE MOLECULE INFERENCE ─────────
def predict_single(sample):
    loader = DataLoader([sample], batch_size=1)
    batch = next(iter(loader)).to(DEVICE)

    with torch.no_grad():
        preds_dict, _ = model(batch)

    result = {}
    for task, pred in preds_dict.items():
        if task in CLF_TASKS:
            result[task] = float(torch.sigmoid(pred).item())
        else:
            result[task] = float(pred.item())

    return result


# DEMO
print("\n=== SINGLE MOLECULE DEMO ===")
sample = test_data[0]
result = predict_single(sample)

for k, v in result.items():
    print(f"{k}: {v:.4f}")
