"""Shared style, data access and output for the paper figures. Numbers come only from .mem/results/*.json."""
import json
import statistics as st
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / ".mem" / "results"
OUT = Path(__file__).resolve().parent / "out"

MM = 1 / 25.4
SINGLE, WIDE = 90 * MM, 190 * MM            # Elsevier single and double column widths
INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
GNN, MLP, XGB = "#257de0", "#f47230", "#00b894"
SHAPE, INJECT = "#6a4ce2", "#f2a600"        # feature/shaping attack, structure/injection attack

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 7.5,
    "axes.titlesize": 8, "axes.labelsize": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "text.color": INK, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": "#bdbdbd", "axes.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.5,
    "xtick.major.size": 2, "ytick.major.size": 2, "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "legend.frameon": False, "pdf.fonttype": 42, "ps.fonttype": 42, "mathtext.default": "regular",
})


def load(exp):
    return json.loads((RESULTS / f"{exp}.json").read_text())


def flat(r):
    return {k: (v["final"] if isinstance(v, dict) else v) for k, v in r["metrics"].items()}


def run(exp, label):
    """Metrics {key: value} of the one finished run with this label."""
    hits = [r for r in load(exp)["runs"] if r.get("label") == label and r.get("status") == "finished"]
    assert len(hits) == 1, (exp, label, len(hits))
    return flat(hits[0])


def mean(x):
    return st.fmean(x)


def num(x):
    return f"{x:+.3f}".replace("-", "−")


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    blank = {k: None for k in ("Creator", "Producer", "CreationDate")}
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02, metadata=blank)
    plt.close(fig)
    print(OUT / f"{name}.pdf")
