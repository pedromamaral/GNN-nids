"""F1: test-time ablation of the k-NN graph (C1a). E027 (UNSW, L=1), E034 (UNSW, L=2,3), E032 (ToN)."""
from figlib import *

SEEDS = range(42, 47)
e27, e34, e32 = (flat(load(e)["runs"][0]) for e in ("E027", "E034", "E032"))
configs = [("GCN, 1 layer", e27, "unsw/gcn"), ("GCN, 2 layers", e34, "unsw/gcn_L2"), ("GCN, 3 layers", e34, "unsw/gcn_L3"),
           ("GAT, 1 layer", e27, "unsw/gat"), ("GAT, 2 layers", e34, "unsw/gat_L2"), ("GAT, 3 layers", e34, "unsw/gat_L3"),
           ("GCN, 1 layer", e32, "ton/gcn")]
y = [0, 1, 2, 3.4, 4.4, 5.4, 7.6]
graphs = [("knn", "k-NN graph", GNN, "o"), ("none", "edges removed", MLP, "D"), ("random", "random neighbours", "#8a8a8a", "s")]


def f1(m, p, g):
    return [m[f"{p}/-/{s}/{g}/f1"] for s in SEEDS]


fig, (a, b) = plt.subplots(1, 2, figsize=(WIDE, 70 * MM), sharey=True, gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.06})
for yy, (_, m, p) in zip(y, configs):
    for (g, lab, c, mk), dy in zip(graphs, (-0.26, 0, 0.26)):
        v = f1(m, p, g)
        a.scatter(v, [yy + dy] * 5, s=9, color=c, marker=mk, alpha=0.45, linewidths=0)
        a.scatter([mean(v)], [yy + dy], s=26, color=c, marker=mk, edgecolors="white", linewidths=0.6, zorder=3, label=lab if yy == 0 else None)
    d = [k - n for k, n in zip(f1(m, p, "knn"), f1(m, p, "none"))]
    b.scatter(d, [yy] * 5, s=9, color=GNN, alpha=0.45, linewidths=0)
    b.scatter([mean(d)], [yy], s=26, color=GNN, edgecolors="white", linewidths=0.6, zorder=3)
    b.annotate(num(mean(d)), (min(d), yy), xytext=(-6, 0), textcoords="offset points", ha="right", va="center", fontsize=7)
a.set_yticks(y, [c[0] for c in configs]); a.set_ylim(8.2, -1.3)
for yy, t in ((-0.85, "UNSW-NB15"), (6.9, "ToN-IoT")):
    a.annotate(t, (0, yy), xycoords=("axes fraction", "data"), xytext=(-4, 0), textcoords="offset points", ha="right", va="center", fontweight="bold", fontsize=7)
a.set_xlim(0, 1.02); a.set_xlabel("Test F1"); a.set_title("(a) F1 under three graphs at test time", loc="left")
b.set_xlim(-0.047, 0.008); b.axvline(0, color=MUTED, lw=0.7)
b.set_xlabel("F1 (k-NN graph) − F1 (edges removed)"); b.set_title("(b) Effect of the k-NN graph", loc="left")
for ax in (a, b):
    ax.grid(axis="x"); ax.axhline(6.4, color="#bdbdbd", lw=0.5); ax.tick_params(axis="y", length=0, labelcolor=INK)
fig.legend(*a.get_legend_handles_labels(), loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.1), handletextpad=0.2)
save(fig, "f1_knn_ablation")
