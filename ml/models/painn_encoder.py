import torch
import torch.nn as nn
from torch_geometric.nn import (
    MessagePassing,
    global_add_pool,
    global_mean_pool,
    radius_graph,
)
from torch_scatter import scatter


class RBFExpansion(nn.Module):
    def __init__(self, cutoff: float = 10.0, num_rbf: int = 20):
        super().__init__()
        centers = torch.linspace(0, cutoff, num_rbf)
        self.register_buffer("centers", centers)
        self.width = (cutoff / num_rbf) ** 2

    def forward(self, dist):
        return torch.exp(-((dist.unsqueeze(-1) - self.centers) ** 2) / self.width)


class PaiNNMessage(MessagePassing):
    def __init__(self, hidden_dim: int, num_rbf: int = 20):
        super().__init__(aggr="add", node_dim=0)

        self.msg_scalar = nn.Sequential(
            nn.Linear(hidden_dim + num_rbf, hidden_dim),
            nn.SiLU(),
            nn.Linear(hidden_dim, hidden_dim * 3),
        )
        self.msg_vector = nn.Linear(num_rbf, hidden_dim * 3, bias=False)

    def forward(self, s, v, edge_index, r_ij, r_hat_ij, rbf):
        return self.propagate(edge_index, s=s, v=v, rbf=rbf, r_hat_ij=r_hat_ij)

    def message(self, s_j, v_j, rbf, r_hat_ij):
        phi = self.msg_scalar(torch.cat([s_j, rbf], dim=-1))  # [E, 3*hidden]
        W = self.msg_vector(rbf)  # [E, 3*hidden]
        phi_w = phi * W

        a, b, c = torch.chunk(phi_w, 3, dim=-1)

        ds = a
        dv = b.unsqueeze(1) * v_j + c.unsqueeze(1) * r_hat_ij.unsqueeze(-1)

        dv_flat = dv.reshape(dv.shape[0], -1)  # [E, 3*hidden]
        return torch.cat([ds, dv_flat], dim=-1)  # [E, 4*hidden]

    def aggregate(self, inputs, index, dim_size=None):
        hidden_dim = inputs.shape[-1] // 4
        ds = inputs[..., :hidden_dim]  # [E, hidden]
        dv_flat = inputs[..., hidden_dim:]  # [E, 3*hidden]
        dv = dv_flat.reshape(dv_flat.shape[0], 3, hidden_dim)  # [E, 3, hidden]

        ds_agg = scatter(ds, index, dim=0, dim_size=dim_size, reduce="sum")
        dv_agg = scatter(dv, index, dim=0, dim_size=dim_size, reduce="sum")
        return ds_agg, dv_agg

    def update(self, aggr_out):
        return aggr_out


class PaiNNUpdate(nn.Module):
    def __init__(self, hidden_dim: int):
        super().__init__()
        self.U = nn.Linear(hidden_dim, hidden_dim, bias=False)
        self.V = nn.Linear(hidden_dim, hidden_dim, bias=False)

        self.update_net = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.SiLU(),
            nn.Linear(hidden_dim, hidden_dim * 3),
        )
        self.s_norm = nn.LayerNorm(hidden_dim)

    def forward(self, s, v, ds, dv):
        v = v + dv

        Uv = self.U(v)  # [N, 3, hidden]
        Vv = self.V(v)  # [N, 3, hidden]

        VvVv = (Vv * Vv).sum(dim=1)  # [N, hidden]
        UvVv = (Uv * Vv).sum(dim=1)  # [N, hidden]

        gate_input = torch.cat([s + ds, VvVv], dim=-1)
        out = self.update_net(gate_input)
        a, b, c = torch.chunk(out, 3, dim=-1)

        ds_update = a + b * UvVv
        dv_update = c.unsqueeze(1) * Uv

        s = self.s_norm(s + ds_update)  # LayerNorm after residual — prevents explosion
        v = v + dv_update
        return s, v


class PaiNNEncoder(nn.Module):
    def __init__(
        self,
        hidden_dim: int = 128,
        out_dim: int = 256,
        num_layers: int = 3,
        num_rbf: int = 20,
        cutoff: float = 10.0,
        dropout: float = 0.1,
    ):
        super().__init__()
        self.cutoff = cutoff
        self.dropout = nn.Dropout(dropout)

        self.input_proj = nn.Linear(9, hidden_dim)
        self.rbf = RBFExpansion(cutoff=cutoff, num_rbf=num_rbf)

        self.message_layers = nn.ModuleList(
            [PaiNNMessage(hidden_dim, num_rbf) for _ in range(num_layers)]
        )
        self.update_layers = nn.ModuleList(
            [PaiNNUpdate(hidden_dim) for _ in range(num_layers)]
        )

        self.proj = nn.Sequential(
            nn.Linear(hidden_dim * 2, out_dim),
            nn.SiLU(),
            nn.Dropout(dropout),
        )

    def forward(self, x, edge_index, edge_attr, batch, pos, return_vectors=False):
        edge_index = radius_graph(pos, r=self.cutoff, batch=batch, max_num_neighbors=32)

        pos_i = pos[edge_index[0]]
        pos_j = pos[edge_index[1]]
        r_vec = pos_i - pos_j
        r_ij = r_vec.norm(dim=-1)
        r_hat = r_vec / (r_ij.unsqueeze(-1) + 1e-8)
        rbf = self.rbf(r_ij)

        s = self.input_proj(x)
        v = torch.zeros(s.shape[0], 3, s.shape[1], device=x.device)

        for msg_layer, upd_layer in zip(self.message_layers, self.update_layers):
            ds, dv = msg_layer(s, v, edge_index, r_ij, r_hat, rbf)

            # Guard vector messages — only fires if conformer geometry is bad
            dv = torch.nan_to_num(dv, nan=0.0, posinf=5.0, neginf=-5.0)

            # Rescale only when norm exceeds cap — safe for small norms
            dv_norm = dv.norm(dim=1, keepdim=True).clamp(min=1e-8)
            scale = (10.0 / dv_norm).clamp(max=1.0)  # 1.0 if norm<=10, <1.0 if over
            dv = dv * scale

            s, v = upd_layer(s, v, ds, dv)

        h_mean = global_mean_pool(s, batch)
        h_add = global_add_pool(s, batch)
        h_pool = torch.cat([h_mean, h_add], dim=-1)
        out = self.proj(h_pool)

        if return_vectors:
            return (out, s, v)
        return out
