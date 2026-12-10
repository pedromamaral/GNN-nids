"""F4: recall lost to shaping, injection and the best joint split at equal byte budget (C4). CTU-13: E020; ToN: E026."""
from figlib import *

SEEDS = range(42, 47)
sets = [("CTU-13 (1% FPR)", {s: run("E020", f"main_s{s}") for s in SEEDS}, (0.05, 0.1, 0.25, 0.5)),
        ("ToN-IoT (5% FPR)", {int(r["dir"].split("seed_")[1][:2]): flat(r) for r in load("E026")["runs"]}, (0.1, 0.5))]
dets = [("gnn_ip/white", "E-GraphSAGE (IP)"), ("mlp_host_ip/white", "MLP + host"), ("xgb_host_ip/transfer", "XGBoost + host (transfer)"), ("xgb_plain/transfer", "XGBoost (transfer)")]
conds = [("delta_A", "shaping only", SHAPE, "o", SHAPE), ("delta_B", "injection only", INJECT, "s", INJECT), ("delta_Cstar", "best split of the budget", INK, "D", "white")]
fig, axes = plt.subplots(2, 4, figsize=(WIDE, 96 * MM), sharey="row", gridspec_kw={"wspace": 0.1, "hspace": 0.3})
for i, (row, (dname, runs, betas)) in enumerate(zip(axes, sets)):
    assert len(runs) == 5
    for ax, (det, title) in zip(row, dets):
        for (cond, lab, c, mk, face), dx in zip(conds, (-0.2, 0, 0.2)):
            for x, b in enumerate(betas):
                v = [mean([m[f"{det}/{a}/off/{b:g}/{cond}"] for a in (0, 1)]) for m in runs.values()]
                ax.plot([x + dx] * 2, [min(v), max(v)], color=c, lw=0.9, zorder=2)
                ax.scatter([x + dx], [mean(v)], s=16, color=face, marker=mk, edgecolors=c, linewidths=0.9, zorder=3, label=lab if x == 0 else None)
        ax.axhline(0, color=MUTED, lw=0.6, zorder=1); ax.grid(axis="y"); ax.set_xticks(range(len(betas)), [f"{b:g}" for b in betas]); ax.set_xlim(-0.5, len(betas) - 0.5)
        if i == 0:
            ax.set_title(title, fontsize=7.5)
        else:
            ax.set_xlabel("Byte budget β")
    row[0].set_ylabel(f"{dname}\nrecall lost")
fig.legend(*axes[0][0].get_legend_handles_labels(), loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.06), handletextpad=0.2)
save(fig, "f4_joint_budget")
