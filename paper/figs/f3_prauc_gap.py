"""F3: PR-AUC of endpoint GNNs and tabular detectors (C2). ToN: E019; CTU-13 (class-weighted): E018, E030, E035."""
from figlib import *

ton, ctu = load("E019")["threshold_free"], load("E018")["threshold_free"]
l13 = flat(load("E035")["runs"][0])
res = flat([r for r in load("E030")["runs"] if "threshold_free" in str(r["dir"])][0])
SEEDS = range(42, 47)
tf = lambda d, k: [d["point"][f"{k}/{s}"]["pr_auc"] for s in SEEDS]
fl = lambda d, k: [d[f"point/{k}/{s}/pr_auc"] for s in SEEDS]
panels = [
    ("(a) ToN-IoT", ton, "hostipport:xgboost", [
        ("E-GraphSAGE, IP", tf(ton, "ip"), GNN, "o"), ("E-GraphSAGE, IP:port", tf(ton, "ipport"), GNN, "o"),
        ("E-GraphSAGE, isolated", tf(ton, "isolated"), GNN, "o"),
        ("MLP + host (IP:port)", tf(ton, "hostipport:mlp"), MLP, "D"), ("MLP + host (IP)", tf(ton, "hostip:mlp"), MLP, "D"), ("MLP", tf(ton, "plain:mlp"), MLP, "D"),
        ("XGBoost + host (IP:port)", tf(ton, "hostipport:xgboost"), XGB, "s"), ("XGBoost + host (IP)", tf(ton, "hostip:xgboost"), XGB, "s"), ("XGBoost", tf(ton, "plain:xgboost"), XGB, "s")]),
    ("(b) CTU-13", ctu, "hostip_cw:mlp", [
        ("E-GraphSAGE, IP (2 layers)", tf(ctu, "ip"), GNN, "o"), ("E-GraphSAGE, IP (1 layer)", fl(l13, "L1"), GNN, "o"), ("E-GraphSAGE, IP (3 layers)", fl(l13, "L3"), GNN, "o"),
        ("Edge-GAT, IP", fl(res, "eresgat_ip"), GNN, "o"), ("E-GraphSAGE, IP:port", tf(ctu, "ipport"), GNN, "o"), ("E-GraphSAGE, isolated", tf(ctu, "isolated"), GNN, "o"),
        ("MLP + host (IP)", tf(ctu, "hostip_cw:mlp"), MLP, "D"), ("MLP", tf(ctu, "plain_cw:mlp"), MLP, "D"),
        ("XGBoost + host (IP)", tf(ctu, "hostip_cw:xgboost"), XGB, "s"), ("XGBoost", tf(ctu, "plain_cw:xgboost"), XGB, "s")]),
]
fig, axes = plt.subplots(1, 2, figsize=(WIDE, 72 * MM), gridspec_kw={"wspace": 0.52})
for ax, (title, d, best, rows) in zip(axes, panels):
    g = d["gaps"]["pr_auc"]
    assert g["best_competitor"] == best, g["best_competitor"]
    yy, ys = 0.0, []
    for i, (lab, v, c, mk) in enumerate(rows):
        if i and c != rows[i - 1][2]:
            yy += 0.5
        ys.append(yy)
        ax.scatter(v, [yy] * 5, s=10, color=c, marker=mk, alpha=0.45, linewidths=0)
        ax.scatter([mean(v)], [yy], s=30, color=c, marker=mk, edgecolors="white", linewidths=0.6, zorder=3)
        yy += 1
    ax.axvline(mean(rows[0][1]), color=GNN, lw=0.7, zorder=0); ax.axvline(max(mean(r[1]) for r in rows), color=INK, lw=0.7, zorder=0)
    ax.set_title(f"{title}\nE-GraphSAGE (IP) − best tabular: {num(g['mean'])} [{num(g['ci95_mean'][0])}, {num(g['ci95_mean'][1])}]", loc="left", fontsize=7.5)
    ax.set_yticks(ys, [r[0] for r in rows]); ax.tick_params(axis="y", length=0, labelcolor=INK); ax.set_ylim(ys[-1] + 0.6, -0.6)
    ax.grid(axis="x"); ax.set_xlabel("PR-AUC")
save(fig, "f3_prauc_gap")
