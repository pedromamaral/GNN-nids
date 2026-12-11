"""T5: rank correlation of clean metrics with the recall lost to shaping, over 15 training seeds (K16). E021, E031; Edge-GAT: E030."""
from tablib import *

N = range(42, 57)
e21 = {s: run("E021", f"seed{s}") for s in N}
ens = {e: run("E031", f"ens_{e}") for e in (42, 47, 52)}
loss = lambda m, det, kind: mean([m[f"{det}/{kind}/{a}/off/0.5/delta_A"] for a in (0, 1)])
white = [loss(e21[s], "gnn_ip", "white") for s in N]
top = [max(w, loss(ens[42 + 5 * ((s - 42) // 5)], f"gnn_s{s}", "transfer")) for s, w in zip(N, white)]
mlp = [loss(e21[s], "mlp_host_ip", "white") for s in N]

e30 = {int(r["dir"].split("seed_")[1][:2]): flat(r) for r in load("E030")["runs"] if "/E030/seed_" in r["dir"]}
res = [max(loss(e30[s], "gnn_ip", "white"), loss(run("E030", f"ens_{42 + 5 * ((s - 42) // 5)}"), f"gnn_s{s}", "transfer")) for s in N]


def ranks(x):
    return [sum(v < a for v in x) + (sum(v == a for v in x) + 1) / 2 for a in x]


def rho(x, y):
    return st.correlation(ranks(x), ranks(y))


preds = [("Recall at 1\\% FPR", "clean_stats/{d}/test_recall_at_1pct_fpr"), ("Recall at threshold 0.5", "{d}/0/-/0.0/0.0/clean/recall_05"), ("Test PR-AUC", "clean_stats/{d}/test_pr_auc"),
         ("Mean logit margin of malicious flows", "clean_stats/{d}/mean_malicious_logit_margin"), ("Threshold at 1\\% FPR", "clean_stats/{d}/threshold"),
         ("Validation F1", "clean_stats/{d}/val_f1"), ("Validation ROC-AUC", "clean_stats/{d}/val_roc_auc")]


def col(key, det, y, src=e21):
    k = key.format(d=det)
    return f3(rho([src[s][k] for s in N], y), True) if all(k in src[s] for s in N) else DASH


body = [row(n, col(k, "gnn_ip", white), col(k, "gnn_ip", top), col(k, "gnn_ip", res, e30), col(k, "mlp_host_ip", mlp)) for n, k in preds]
cv = lambda v: f"{st.stdev(v) / mean(v):.2f}"
body += [r"\midrule", row("Recall lost, mean", *(f3(mean(v)) for v in (white, top, res, mlp))), row("Recall lost, range", *(rng(v) for v in (white, top, res, mlp))), row("Coefficient of variation", *(cv(v) for v in (white, top, res, mlp)))]
head = [r" & \multicolumn{2}{c}{E-GraphSAGE (IP)} & Edge-GAT (IP) & MLP + host \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-4}\cmidrule(lr){5-5}", row("Clean metric", "white-box", "stronger attack", "stronger attack", "white-box")]
caption = (r"Can clean performance predict robustness? Spearman correlation between clean metrics and the recall lost to shaping ($\beta=0.5$, 1\% FPR) on CTU-13, over 15 training seeds. "
           r"``Stronger attack'' takes, per seed, the larger loss from the white-box attack and from one crafted on an ensemble of five seeds. "
           r"Edge-GAT's correlations are dominated by its clean recall, which varies from 0.17 to 0.98 and bounds the recall that can be lost; E-GraphSAGE's clean recall is nearly constant. "
           r"With $n=15$, $|\rho|>0.52$ is significant at the 5\% level before correction for seven tests.")
write("t5_predictors", caption, "lrrrr", head, body)
