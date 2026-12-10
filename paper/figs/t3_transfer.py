"""T3: PR-AUC gaps on CTU-13 families and hosts never seen infected in training (C3). E022, E028."""
from tablib import *

pairs = run("E022", "E022_threshold_free_pairs.json")
hosts = flat(load("E028")["runs"][0])
comps = [("MLP: host context $-$ none", "hostip_cw:mlp", "plain_cw:mlp"), ("XGBoost: host context $-$ none", "hostip_cw:xgboost", "plain_cw:xgboost"),
         ("E-GraphSAGE: IP graph $-$ isolated", "ip", "isolated"), None,
         ("E-GraphSAGE $-$ XGBoost", "ip", "plain_cw:xgboost"), ("E-GraphSAGE $-$ MLP + host", "ip", "hostip_cw:mlp"), ("E-GraphSAGE $-$ XGBoost + host", "ip", "hostip_cw:xgboost")]


def family(a, b):
    seeds = [pairs[f"point/{a}/{s}/pr_auc"] - pairs[f"point/{b}/{s}/pr_auc"] for s in SEEDS]
    k = f"pair_gaps/{a}-{b}/pr_auc"
    ci = (pairs[f"{k}/ci95_lo"], pairs[f"{k}/ci95_hi"]) if f"{k}/mean" in pairs else (pairs["gaps/pr_auc/ci95_mean/lo"], pairs["gaps/pr_auc/ci95_mean/hi"])
    m = pairs[f"{k}/mean"] if f"{k}/mean" in pairs else pairs["gaps/pr_auc/mean"]
    assert abs(m - mean(seeds)) < 1e-6, (a, b, m, mean(seeds))
    return f3(m, True), f"[{f3(ci[0], True)}, {f3(ci[1], True)}]", f"{sum(x > 0 for x in seeds)}/5"


def host(a, b):
    g = [hosts[f"metrics/unseen/{a}/{s}/pr_auc"] - hosts[f"metrics/unseen/{b}/{s}/pr_auc"] for s in SEEDS]
    return f3(mean(g), True), rng(g, True), f"{sum(x > 0 for x in g)}/5"


body = [r"\addlinespace" if c is None else row(c[0], *family(*c[1:]), *host(*c[1:])) for c in comps]
head = [r" & \multicolumn{3}{c}{Unseen botnet families} & \multicolumn{3}{c}{Unseen infected hosts} \\", r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
        row("PR-AUC difference", "Gap", "95\\% CI", "Seeds $>0$", "Gap", "Seed range", "Seeds $>0$")]
caption = ("Transfer of host context on CTU-13: differences in PR-AUC, mean over five training seeds. Tabular models are class-weighted. "
           "Left: test families absent from training, with block-bootstrap confidence intervals. Right: the nine bot hosts of the default test split that are never infected in training; "
           "their families are seen. The two columns use different splits, so their magnitudes are not comparable, and no split is both family- and host-disjoint.")
write("t3_transfer", caption, "lrrcrrc", head, body)
