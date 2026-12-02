"""
E-ResGAT: edge-feature graph attention with residual connections, for endpoint graphs (E030).

Same task interface as EGraphSAGE_NIDS (endpoint graph, flows are edges, each flow is classified
from the final states of its two endpoints, edges mirrored for message passing), but the
neighbourhood mean is replaced by multi-head attention over incident flows and every layer has a
residual connection. Attention keys and values are computed from [neighbour state || flow features],
so flow features shape both the weights and the messages (node features are constant in our
protocol, so attention on node state alone would be uninformative).
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.data import Data
from torch_geometric.nn import MessagePassing
from torch_geometric.utils import softmax

from .base import BaseGNN


class EdgeResGATConv(MessagePassing):
	"""h_v' = LN(res(h_v) + W_o sum_heads sum_{(u,v)} a_uv W_v [h_u || e_uv]); a = softmax(q_v . k_uv / sqrt(d))."""

	def __init__(self, node_dim: int, edge_dim: int, out_dim: int, heads: int = 4, dropout: float = 0.0):
		super().__init__(aggr="add", node_dim=0)
		if out_dim % heads != 0:
			raise ValueError("out_dim must be divisible by heads")
		self.heads, self.head_dim, self.attn_dropout = heads, out_dim // heads, float(dropout)
		self.q = nn.Linear(node_dim, out_dim)
		self.k = nn.Linear(node_dim + edge_dim, out_dim)
		self.v = nn.Linear(node_dim + edge_dim, out_dim)
		self.out = nn.Linear(out_dim, out_dim)
		self.res = nn.Identity() if node_dim == out_dim else nn.Linear(node_dim, out_dim, bias=False)
		self.norm = nn.LayerNorm(out_dim)

	def forward(self, x: torch.Tensor, edge_index: torch.Tensor, edge_attr: torch.Tensor) -> torch.Tensor:
		agg = self.propagate(edge_index, x=x, edge_attr=edge_attr, size=(x.size(0), x.size(0)))
		return self.norm(self.res(x) + self.out(agg))

	def message(self, x_i, x_j, edge_attr, index, ptr, size_i):
		m = torch.cat([x_j, edge_attr], dim=-1)
		q = self.q(x_i).view(-1, self.heads, self.head_dim)
		k = self.k(m).view(-1, self.heads, self.head_dim)
		v = self.v(m).view(-1, self.heads, self.head_dim)
		alpha = softmax((q * k).sum(-1) / self.head_dim ** 0.5, index, ptr, size_i)
		alpha = F.dropout(alpha, p=self.attn_dropout, training=self.training)
		return (v * alpha.unsqueeze(-1)).reshape(-1, self.heads * self.head_dim)


class EResGAT_NIDS(BaseGNN):
	"""Edge classification on endpoint graphs. Returns logits of shape [num_flows, num_classes]."""

	def __init__(
		self,
		num_node_features: int,
		num_edge_features: int,
		hidden_dim: int,
		num_classes: int = 2,
		dropout: float = 0.5,
		hidden_layers: int = 2,
		heads: int = 4,
	):
		super().__init__(num_node_features, hidden_dim, num_classes, dropout)
		self.num_edge_features = num_edge_features
		dims = [num_node_features] + [hidden_dim] * hidden_layers
		self.convs = nn.ModuleList(
			EdgeResGATConv(dims[i], num_edge_features, dims[i + 1], heads=heads, dropout=0.0) for i in range(hidden_layers)
		)
		self.classifier = nn.Linear(2 * hidden_dim, num_classes)

	def get_embeddings(self, data: Data) -> torch.Tensor:
		edge_index, edge_attr = data.edge_index, data.edge_attr
		both = torch.cat([edge_index, edge_index.flip(0)], dim=1)
		both_attr = torch.cat([edge_attr, edge_attr], dim=0)
		h = data.x
		for conv in self.convs:
			h = F.relu(conv(h, both, both_attr))
			h = F.dropout(h, p=self.dropout, training=self.training)
		return h

	def forward(self, data: Data) -> torch.Tensor:
		h = self.get_embeddings(data)
		src, dst = data.edge_index
		return self.classifier(torch.cat([h[src], h[dst]], dim=-1))
