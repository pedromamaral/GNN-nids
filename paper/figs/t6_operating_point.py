"""T6: thresholds chosen on validation against the chronologically later test data. ToN: E019, E025; CTU-13: E016, E020."""
from tablib import *

ton, ctu = load("E019")["threshold_free"], load("E016")
e25 = [flat(r) for r in load("E025")["runs"]]
e20 = [run("E020", f"main_s{s}") for s in SEEDS]
pt = lambda d, k, m: f3(mean([d["point"][f"{k}/{s}"][m] for s in SEEDS]))
dets = [("E-GraphSAGE (IP)", "gnn_ip", "ip", "ip"), ("MLP + host", "mlp_host_ip", "hostip:mlp", "hostip:mlp"), ("XGBoost + host", "xgb_host_ip", "hostip:xgboost", "hostip:xgboost"), ("XGBoost", "xgb_plain", "plain:xgboost", "plain:xgboost")]
pct = lambda v: f"{100 * min(v):.1f}--{100 * max(v):.1f}\\%"
op = lambda d, k: [m[f"clean_op/{d}/{k}"] for m in e25]
body = [block("NF-ToN-IoT-v3", 6)]
body += [row(r"\quad " + n, pct(op(d, "fpr_val_thr_1")), rng(op(d, "recall_test_thr_1")), rng(op(d, "recall_test_thr_5")), pt(ton, t, "f1_05"), pt(ton, t, "f1_tuned")) for n, d, t, _ in dets]
body += [r"\addlinespace", block("CTU-13", 6)]
for n, d, _, c in dets:
    r = [m[f"{d}/0/-/0.0/0.0/clean/recall"] for m in e20]
    body.append(row(r"\quad " + n, DASH, rng(r), DASH, pt(ctu, c, "f1_05"), pt(ctu, c, "f1_tuned")))
head = [r" & Test FPR at a threshold & \multicolumn{2}{c}{Recall at a test FPR of} & \multicolumn{2}{c}{F1, threshold} \\", r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}",
        row("Detector", "set for 1\\% on validation", "1\\%", "5\\%", "0.5", "tuned on validation")]
caption = ("Operating points chosen on validation data transfer unreliably to test data. Ranges are over five training seeds; F1 is the mean. "
           "A threshold set for 1\\% false positives on validation should give 1\\% on test. Tabular models are unweighted. -- not measured.")
write("t6_operating_point", caption, "lrrrrr", head, body)
