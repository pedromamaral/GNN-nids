"""F5: recall lost to shaping (beta = 0.5) per training seed (K16). CTU-13: E021, E031 (ensemble transfer); ToN: E026."""
from figlib import *

w = lambda m, det, kind="white": mean([m[f"{det}/{kind}/{a}/off/0.5/delta_A"] for a in (0, 1)])
gnn, mlp, tr = {}, {}, {}
for s in range(42, 57):
    m = run("E021", f"seed{s}")
    gnn[s], mlp[s] = w(m, "gnn_ip"), w(m, "mlp_host_ip")
    tr[s] = w(run("E031", f"ens_{42 + 5 * ((s - 42) // 5)}"), f"gnn_s{s}", "transfer")
top = {s: max(gnn[s], tr[s]) for s in gnn}
ton = {int(r["dir"].split("seed_")[1][:2]): flat(r) for r in load("E026")["runs"]}

fig, (a, b) = plt.subplots(1, 2, figsize=(WIDE, 64 * MM), gridspec_kw={"width_ratios": [3, 1.15], "wspace": 0.18})
order = sorted(top, key=top.get)
for x, s in enumerate(order):
    a.plot([x] * 2, [top[s], mlp[s]], color="#d0d0d0", lw=1, zorder=1)
    if tr[s] > gnn[s]:
        a.plot([x] * 2, [gnn[s], top[s]], color=GNN, lw=0.8, zorder=2)
pos = {s: x for x, s in enumerate(order)}
a.scatter(pos.values(), [top[s] for s in pos], s=28, color=GNN, zorder=4, linewidths=0, label="E-GraphSAGE, stronger of white-box and ensemble-transfer attack")
weak = [s for s in order if tr[s] > gnn[s]]
a.scatter([pos[s] for s in weak], [gnn[s] for s in weak], s=22, facecolors="white", edgecolors=GNN, linewidths=1, zorder=4, label="E-GraphSAGE, white-box attack only")
a.scatter(pos.values(), [mlp[s] for s in pos], s=22, color=MLP, marker="D", zorder=3, linewidths=0, label="MLP + host")
a.set_xticks(range(15), order); a.set_xlabel("Training seed, sorted"); a.set_ylabel("Recall lost at 1% FPR"); a.set_ylim(0, 0.72); a.set_title("(a) CTU-13", loc="left")
tg, tm = ({s: w(m, d) for s, m in ton.items()} for d in ("gnn_ip", "mlp_host_ip"))
o2 = sorted(tg, key=tg.get)
for x, s in enumerate(o2):
    b.plot([x] * 2, [tg[s], tm[s]], color="#d0d0d0", lw=1, zorder=1)
b.scatter(range(5), [tm[s] for s in o2], s=22, color=MLP, marker="D", zorder=3, linewidths=0)
b.scatter(range(5), [tg[s] for s in o2], s=22, facecolors="white", edgecolors=GNN, linewidths=1, zorder=4)
b.set_xticks(range(5), o2); b.set_xlim(-0.6, 4.6); b.set_xlabel("Training seed, sorted"); b.set_ylabel("Recall lost at 5% FPR"); b.set_ylim(bottom=0); b.set_title("(b) ToN-IoT", loc="left")
for ax in (a, b):
    ax.grid(axis="y"); ax.tick_params(axis="x", length=0)
fig.legend(*a.get_legend_handles_labels(), loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.14), handletextpad=0.2)
v = sorted(top.values())
print("max(white-box, transfer): range %.3f-%.3f, CV %.2f" % (v[0], v[-1], st.stdev(v) / mean(v)))
save(fig, "f5_seed_lottery")
