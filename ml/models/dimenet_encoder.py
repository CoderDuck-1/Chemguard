import torch
import torch.nn as nn
from torch_geometric.nn import DimeNetPlusPlus, global_mean_pool


class DimeNetEncoder(nn.Module):
    def __init__(
        self,
        hidden_dim: int = 128,
        out_dim: int = 256,
        num_blocks: int = 3,
        int_emb_size: int = 64,
        basis_emb_size: int = 8,
        out_emb_channels: int = 256,
        num_spherical: int = 7,
        num_radial: int = 6,
        cutoff: float = 10.0,
        dropout: float = 0.1,
    ):
        super().__init__()

        self.dimenet = DimeNetPlusPlus(
            hidden_channels=hidden_dim,
            out_channels=hidden_dim,
            num_blocks=num_blocks,
            int_emb_size=int_emb_size,
            basis_emb_size=basis_emb_size,
            out_emb_channels=out_emb_channels,
            num_spherical=num_spherical,
            num_radial=num_radial,
            cutoff=cutoff,
        )

        self.aux_proj = nn.Linear(8, hidden_dim)

        self.proj = nn.Sequential(
            nn.LayerNorm(hidden_dim),
            nn.Linear(hidden_dim, out_dim),
            nn.SiLU(),
            nn.Dropout(dropout),
        )

    def forward(self, x, edge_index, edge_attr, batch, pos):
        z = x[:, 0].long().clamp(1, 94)

        # Tiny positional noise breaks exact-duplicate atom positions
        # that cause acos denominator = 0 inside DimeNet angle computation.
        # 1e-4 Å is chemically invisible (bond lengths are ~1 Å).
        pos = pos + torch.randn_like(pos) * 1e-4

        h = self.dimenet(z=z, pos=pos, batch=batch)  # [B, hidden_dim]
        h = torch.nan_to_num(h, nan=0.0, posinf=5.0, neginf=-5.0)

        aux = global_mean_pool(self.aux_proj(x[:, 1:]), batch)
        h = h + aux

        return self.proj(h)  # [B, out_dim]
