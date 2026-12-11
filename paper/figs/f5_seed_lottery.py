"""F5: recall lost to shaping (beta = 0.5) per training seed (K16). CTU-13: E021, E031 (ensemble transfer), E030 (E-ResGAT); ToN: E026."""
from figlib import *

w = lambda m, det, kind="white": mean([m[f"{det}/{kind}/{a}/off/0.5/delta_A"] for a in (0, 1)])
gnn, mlp, tr, rec = {}, {}, {}, {}
for s in range(42, 57):
    m = run("E021", f"seed{s}")
    gnn[s], mlp[s] = w(m, "gnn_ip"), w(m, "mlp_host_ip")
    rec[s] = m["clean_stats/gnn_ip/test_recall_at_1pct_fpr"]
    tr[s] = w(run("E031", f"ens_{42 + 5 * ((s - 42) // 5)}"), f"gnn_s{s}", "transfer")
top = {s: max(gnn[s], tr[s]) for s in gnn}
res, rrec = {}, {}
for r in load("E030")["runs"]:
    if "/E030/seed_" in r["dir"]:
        s, m = int(r["dir"].split("seed_")[1][:2]), flat(r)
        rrec[s] = m["clean_stats/gnn_ip/test_recall_at_1pct_fpr"]
        res[s] = max(w(m, "gnn_ip"), w(run("E030", f"ens_{42 + 5 * ((s - 42) // 5)}"), f"gnn_s{s}", "transfer"))
assert sorted(res) == list(range(42, 57))
ton = {int(r["dir"].split("seed_")[1][:2]): flat(r) for r in load("E026")["runs"]}

fig, (a, c, b) = plt.subplots(1, 3, figsize=(WIDE, 64 * MM), gridspec_kw={"width_ratios": [2.3, 1.5, 0.9], "wspace": 0.3})
RES = "#0b3a75"
order = sorted(top, key=top.get)
for x, s in enumerate(order):
    a.plot([x] * 2, [top[s], mlp[s]], color="#d0d0d0", lw=1, zorder=1)
    if tr[s] > gnn[s]:
        a.plot([x] * 2, [gnn[s], top[s]], color=GNN, lw=0.8, zorder=2)
pos = {s: x for x, s in enumerate(order)}
a.scatter(pos.values(), [top[s] for s in pos], s=28, color=GNN, zorder=4, linewidths=0, label="E-GraphSAGE, stronger attack")
weak = [s for s in order if tr[s] > gnn[s]]
a.scatter([pos[s] for s in weak], [gnn[s] for s in weak], s=22, facecolors="white", edgecolors=GNN, linewidths=1, zorder=4, label="E-GraphSAGE, white-box attack only")
a.scatter(pos.values(), [mlp[s] for s in pos], s=22, color=MLP, marker="D", zorder=3, linewidths=0, label="MLP + host")
a.set_xticks(range(15), order); a.set_xlabel("Training seed, sorted"); a.set_ylabel("Recall lost at 1% FPR"); a.set_ylim(0, 0.72); a.set_title("(a) CTU-13, E-GraphSAGE", loc="left")
tg, tm = ({s: w(m, d) for s, m in ton.items()} for d in ("gnn_ip", "mlp_host_ip"))
o2 = sorted(tg, key=tg.get)
for x, s in enumerate(o2):
    b.plot([x] * 2, [tg[s], tm[s]], color="#d0d0d0", lw=1, zorder=1)
b.scatter(range(5), [tm[s] for s in o2], s=22, color=MLP, marker="D", zorder=3, linewidths=0)
b.scatter(range(5), [tg[s] for s in o2], s=22, facecolors="white", edgecolors=GNN, linewidths=1, zorder=4)
b.set_xticks(range(5), o2); b.set_xlim(-0.6, 4.6); b.set_xlabel("Training seed"); b.set_ylabel("Recall lost at 5% FPR"); b.set_ylim(bottom=0); b.set_title("(c) ToN-IoT", loc="left")
c.plot([0, 0.72], [0, 0.72], color=MUTED, lw=0.8, ls=(0, (3, 2)), zorder=1)
c.annotate("all recall lost", (0.46, 0.46), xytext=(-3, 3), textcoords="offset points", rotation=45, rotation_mode="anchor", ha="center", va="bottom", fontsize=6.5, color=MUTED, transform_rotates_text=True)
c.scatter([rec[s] for s in top], [top[s] for s in top], s=28, color=GNN, linewidths=0, zorder=3)
c.scatter([rrec[s] for s in res], [res[s] for s in res], s=28, color=RES, marker="^", linewidths=0, zorder=4, label="E-ResGAT, stronger attack")
c.set_xlim(0, 1.03); c.set_ylim(0, 0.72); c.set_xlabel("Clean recall at 1% FPR"); c.set_ylabel("Recall lost at 1% FPR"); c.set_title("(b) CTU-13, both GNNs", loc="left")
c.grid(axis="x")
for ax in (a, b, c):
    ax.grid(axis="y"); ax.tick_params(axis="x", length=0)
h, l = (x + y for x, y in zip(a.get_legend_handles_labels(), c.get_legend_handles_labels()))
fig.legend(h, l, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.14), handletextpad=0.2)
for name, d in (("E-GraphSAGE", top), ("E-ResGAT", res)):
    v = sorted(d.values())
    print(name, "max(white-box, transfer): range %.3f-%.3f, CV %.2f" % (v[0], v[-1], st.stdev(v) / mean(v)))
save(fig, "f5_seed_lottery")
