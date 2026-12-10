"""F2: feature effect, structure effect and adaptive gain against the k-NN models, UNSW, PGD (C1b). E023, E033."""
from figlib import *

src = {0.05: run("E023", "report"), 0.1: run("E023", "report"), 0.15: flat(load("E033")["runs"][0]), 0.25: flat(load("E033")["runs"][0])}
EPS = sorted(src)
fig, axes = plt.subplots(1, 2, figsize=(140 * MM, 62 * MM), sharey=True, gridspec_kw={"wspace": 0.08})
for ax, model, tag in zip(axes, ("gcn", "gat"), "ab"):
    get = lambda e, k: src[e][f"unsw/{model}/{e:g}/{k}"]
    for key, lab, c, mk in (("pgd/feature", "feature effect", SHAPE, "o"), ("pgd/structure", "structure effect", INJECT, "s")):
        m, s = [get(e, key + "_mean") for e in EPS], [get(e, key + "_std") for e in EPS]
        ax.errorbar(EPS, m, yerr=s, color=c, marker=mk, ms=4.5, lw=1.5, elinewidth=0.8, capsize=0, mec="white", mew=0.5, label=lab)
    ax.plot(EPS, [get(e, "adaptive_gain_mean") for e in EPS], color=INK, marker="^", ms=4.5, lw=1.5, mec="white", mew=0.5, label="adaptive gain")
    ax.set_yscale("log"); ax.set_ylim(3e-4, 1); ax.set_yticks([1e-3, 1e-2, 1e-1, 1], ["0.001", "0.01", "0.1", "1"])
    ax.minorticks_off(); ax.set_xticks(EPS, [f"{e:g}" for e in EPS]); ax.set_xlabel("Perturbation budget ε"); ax.set_xlim(0.035, 0.265)
    ax.set_title(f"({tag}) {model.upper()}", loc="left"); ax.grid(axis="y")
axes[0].set_ylabel("F1 loss (log scale)")
h, l = axes[0].get_legend_handles_labels()
pick = [l.index(x) for x in ("feature effect", "structure effect", "adaptive gain")]
fig.legend([h[i] for i in pick], [l[i] for i in pick], loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.14))
save(fig, "f2_knn_decomp")
