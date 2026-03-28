import torch
import torch.nn as nn
from models.dimenet_encoder import DimeNetEncoder
from models.embeddings_3d import build_embedding
from models.heads import ChemGuardHeads
from models.painn_encoder import PaiNNEncoder

# ───────── IMPORT ONLY WHAT WE NEED ─────────
from models.schnet_encoder import SchNetEncoder

# ───────── EXPERIMENT CONFIG ─────────
EXPERIMENT_CONFIG = {
    "exp1": ("SchNet", "LayerwiseJump"),
    "exp2": ("SchNet", "DualScaleAttention"),
    "exp3": ("SchNet", "NeighborhoodContrastive"),
    "exp4": ("DimeNet", "DualScaleAttention"),
    "exp5": ("DimeNet", "PharmacophoreProjection"),
    "exp6": ("DimeNet", "NeighborhoodContrastive"),
    "exp7": ("PaiNN", "LayerwiseJump"),
    "exp8": ("PaiNN", "VectorNormGate"),
    "exp9": ("PaiNN", "DualScaleAttention"),
    "exp10": ("PaiNN", "NeighborhoodContrastive"),
    "exp11": ("PaiNN", "PharmacophoreProjection"),
    "exp12": ("SchNet", "PharmacophoreProjection"),
    "exp13": ("PaiNN", "VectorNormDualScaleFusion"),
}


# ───────── MODEL WRAPPER ─────────
class ChemGuardModel(nn.Module):
    def __init__(self, encoder, embedding, heads):
        super().__init__()
        self.encoder = encoder
        self.embedding = embedding
        self.heads = heads

    def forward(self, batch):
        enc_out = self.encoder(
            x=batch.x,
            edge_index=batch.edge_index,
            edge_attr=batch.edge_attr,
            batch=batch.batch,
            pos=batch.pos,
        )

        emb = self.embedding(enc_out)

        return self.heads(emb)


# ───────── BUILD MODEL ─────────
def build_model(exp_id: str, device: torch.device):
    encoder_key, _ = EXPERIMENT_CONFIG[exp_id]

    if encoder_key == "SchNet":
        encoder = SchNetEncoder(hidden_dim=128, out_dim=256)
    elif encoder_key == "DimeNet":
        encoder = DimeNetEncoder(hidden_dim=128, out_dim=256)
    else:
        encoder = PaiNNEncoder(hidden_dim=128, out_dim=256)

    embedding = build_embedding(exp_id, enc_out_dim=256, out_dim=256)
    heads = ChemGuardHeads(in_dim=256, hidden_dim=128)

    model = ChemGuardModel(encoder, embedding, heads)
    return model.to(device)
