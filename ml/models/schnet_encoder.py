import torch
import torch.nn as nn
from torch_geometric.nn import SchNet, global_add_pool, global_mean_pool


class SchNetEncoder(nn.Module):
    """
    3D encoder built on SchNet interaction layers.
    Taps node embeddings BEFORE lin1/lin2 (which collapse to [N,1]).
    Gives [N, hidden_dim] atom representations for proper pooling.
    """

    def __init__(
        self,
        hidden_dim: int = 128,
        out_dim: int = 256,
        num_filters: int = 128,
        num_interactions: int = 3,
        num_gaussians: int = 50,
        cutoff: float = 10.0,
        dropout: float = 0.1,
    ):
        super().__init__()
        self.dropout = nn.Dropout(dropout)

        _schnet = SchNet(
            hidden_channels=hidden_dim,
            num_filters=num_filters,
            num_interactions=num_interactions,
            num_gaussians=num_gaussians,
            cutoff=cutoff,
        )

        # Replace z-lookup embedding with projection from 9-dim features
        self.embedding = nn.Linear(9, hidden_dim)
        self.interaction_graph = _schnet.interaction_graph
        self.distance_expansion = _schnet.distance_expansion
        self.interactions = _schnet.interactions
        # lin1/lin2 deliberately excluded — they collapse to [N,1]

        self.proj = nn.Sequential(
            nn.Linear(hidden_dim * 2, out_dim),
            nn.SiLU(),
            nn.Dropout(dropout),
        )

    def forward(self, x, edge_index, edge_attr, batch, pos):
        h = self.embedding(x)  # [N, hidden_dim]
        edge_idx, edge_weight = self.interaction_graph(pos, batch)
        edge_attr_rbf = self.distance_expansion(edge_weight)

        for interaction in self.interactions:
            h = h + interaction(h, edge_idx, edge_weight, edge_attr_rbf)
        # h is [N, hidden_dim] — stop here, skip lin1/lin2

        h_mean = global_mean_pool(h, batch)
        h_add = global_add_pool(h, batch)
        h_pool = torch.cat([h_mean, h_add], dim=-1)  # [B, hidden_dim*2]

        return self.proj(h_pool)  # [B, out_dim]
