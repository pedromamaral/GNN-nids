"""T4: joint gain G and superadditivity S per detector (C4). CTU-13: E021 (15 seeds), E020 (transfer detectors); ToN: E026."""
from tablib import *

e21 = {s: run("E021", f"seed{s}") for s in range(42, 57)}
e20 = {s: run("E020", f"main_s{s}") for s in SEEDS}
e26 = {int(r["dir"].split("seed_")[1][:2]): flat(r) for r in load("E026")["runs"]}
B = 0.5


def s_from_rows(m, det, a):
    """S at rho = 0.5: joint loss minus the losses of the two half-budget single attacks."""
    d = f"{det}/{a}"
    clean = [v for k, v in m.items() if k.startswith(f"{d}/-/") and k.endswith("clean/recall")][0]
    loss = lambda b, rho, c: clean - m[f"{d}/off/{b:g}/{rho}/{c}/recall"]
    return loss(B, 0.5, "C") - loss(B / 2, 0.0, "A") - loss(B / 2, 1.0, "B")


check = {s: mean([s_from_rows(e20[s], "gnn_ip", a) for a in (0, 1)]) - mean([e21[s][f"gnn_ip/white/{a}/off/0.5/S_rho0.5"] for a in (0, 1)]) for s in SEEDS}
assert max(abs(x) for x in check.values()) < 0.005, check


def stats(runs, det, kind):
    at = lambda m, k: mean([m[f"{det}/{kind}/{a}/off/{B:g}/{k}"] for a in (0, 1)])
    a, b, g = ([at(m, k) for m in runs.values()] for k in ("delta_A", "delta_B", "G"))
    s = [mean([m[f"{det}/{kind}/{x}/off/{B:g}/S_rho0.5"] if f"{det}/{kind}/{x}/off/{B:g}/S_rho0.5" in m else s_from_rows(m, det, x) for x in (0, 1)]) for m in runs.values()]
    n = len(runs)
    return f3(mean(a)), f3(mean(b)), f3(mean(g)), f3(max(g)), f"{sum(x >= 0.03 for x in g)}/{n}", f3(mean(s), True), rng(s, True)


dets = [("E-GraphSAGE (IP)", "gnn_ip", "white"), ("MLP + host", "mlp_host_ip", "white"), ("XGBoost + host", "xgb_host_ip", "transfer"), ("XGBoost", "xgb_plain", "transfer")]
body = []
for i, (title, pick) in enumerate((("CTU-13, recall at 1\\% FPR", lambda d: e20 if d.startswith("xgb") else e21), ("NF-ToN-IoT-v3, recall at 5\\% FPR", lambda d: e26))):
    body += ([r"\addlinespace"] if i else []) + [block(title, 8)] + [row(r"\quad " + n, *stats(pick(d), d, k)) for n, d, k in dets]
head = [r" & \multicolumn{2}{c}{Recall lost} & \multicolumn{3}{c}{Joint gain $G$} & \multicolumn{2}{c}{Superadditivity $S$} \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-6}\cmidrule(lr){7-8}",
        row("Detector", "shaping", "injection", "mean", "max", "$G\\ge0.03$", "mean", "seed range")]
caption = (r"Joint against single attacks at equal byte budget ($\beta=0.5$), averaged over training seeds. $G$ is the recall lost to the best split of the budget minus that lost to the better single attack, "
           r"and is never negative because a split may put the whole budget in one attack. $S$ is the recall lost to an even split minus the sum of the losses to each half-budget attack. "
           r"$G\ge0.03$ counts training seeds (15 for E-GraphSAGE and MLP on CTU-13, 5 otherwise). XGBoost is attacked by transfer from the MLP, where a larger budget does not always cost more recall; its gains reflect this and the finer grid of splits tried on CTU-13, not an interaction. Tabular models are unweighted. Absolute values are not comparable between datasets, which use different operating points.")
write("t4_gain", caption, "lrrrrcrr", head, body)
