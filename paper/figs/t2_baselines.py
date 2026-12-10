"""T2: clean test performance of every model. UNSW: E002, E005, E008, E010, E027; ToN: E005, E013, E019, E032; CTU-13: E011, E016, E018."""
from tablib import *


def tab(exp, label, model):
    r = [r for r in load(exp)["runs"] if r["label"] == label][0]["metrics"]
    g = lambda k: (r[f"{model}/{k}"]["final"], r[f"{model}/{k}"]["std"])
    return g("test_f1"), g("test_roc_auc"), None


def tf(d, k):
    return tuple([d["point"][f"{k}/{s}"][m] for s in SEEDS] for m in ("f1_05", "roc_auc", "pr_auc"))


def one(exp, label):
    m = run(exp, label)
    return [m["test_f1"]], [m["test_roc_auc"]], None


def knn(exp, key, roc_label):
    m = flat(load(exp)["runs"][0])
    return [m[f"{key}/-/{s}/knn/f1"] for s in SEEDS], one("E005", roc_label)[1], None


ton, ctu, cw = load("E019")["threshold_free"], load("E016"), load("E018")["threshold_free"]
none = (None, None, None)


def sub(v):
    """mean with the standard deviation as a subscript."""
    if v is None:
        return DASH
    if isinstance(v, list) and len(v) == 1:
        return f3(v[0]) + r"$^\dagger$"
    m, s = v if isinstance(v, tuple) else (mean(v), st.stdev(v))
    return f3(m) + "$_{" + f"{s:.3f}".lstrip("0") + "}$"


blocks = [
    ("Single flows", [
        ("XGBoost", tab("E002", "unsw", "xgboost"), tf(ton, "plain:xgboost"), tf(ctu, "plain:xgboost")),
        ("MLP", tab("E002", "unsw", "mlp"), tf(ton, "plain:mlp"), tf(ctu, "plain:mlp")),
        ("XGBoost, class-weighted", none, none, tf(cw, "plain_cw:xgboost")),
        ("MLP, class-weighted", none, none, tf(cw, "plain_cw:mlp"))]),
    ("Single flows with context", [
        ("XGBoost + host (IP)", tab("E010", "unsw-host-ip", "xgboost"), tf(ton, "hostip:xgboost"), tf(ctu, "hostip:xgboost")),
        ("MLP + host (IP)", tab("E010", "unsw-host-ip", "mlp"), tf(ton, "hostip:mlp"), tf(ctu, "hostip:mlp")),
        ("XGBoost + host (IP), class-weighted", none, none, tf(cw, "hostip_cw:xgboost")),
        ("MLP + host (IP), class-weighted", none, none, tf(cw, "hostip_cw:mlp")),
        ("XGBoost + host (IP:port)", tab("E010", "unsw-host-ipport", "xgboost"), tf(ton, "hostipport:xgboost"), none),
        ("MLP + host (IP:port)", tab("E010", "unsw-host-ipport", "mlp"), tf(ton, "hostipport:mlp"), none),
        ("XGBoost + window", tab("E010", "unsw-window", "xgboost"), tab("E013", "ton-window", "xgboost"), tab("E011", "ctu-window", "xgboost")),
        ("MLP + window", tab("E010", "unsw-window", "mlp"), tab("E013", "ton-window", "mlp"), tab("E011", "ctu-window", "mlp"))]),
    ("$k$-NN flow graph ($k=5$, one layer)", [
        ("GCN", knn("E027", "unsw/gcn", "unsw-gcn"), knn("E032", "ton/gcn", "ton-gcn"), none),
        ("GAT", knn("E027", "unsw/gat", "unsw-gat"), none, none)]),
    ("Endpoint graph (E-GraphSAGE, two layers)", [
        ("IP nodes", one("E008", "unsw-ip"), tf(ton, "ip"), tf(ctu, "ip")),
        ("IP:port nodes", one("E008", "unsw-ipport"), tf(ton, "ipport"), tf(ctu, "ipport")),
        ("isolated flows (no topology)", one("E008", "unsw-isolated"), tf(ton, "isolated"), tf(ctu, "isolated"))]),
]
body = []
for i, (title, rows) in enumerate(blocks):
    body += ([r"\addlinespace"] if i else []) + [block(title, 8)]
    body += [row(r"\quad " + n, sub(u[0]), *(sub(x) for x in t), *(sub(x) for x in c)) for n, u, t, c in rows]
low = min(x[0] for _, rows in blocks for _, u, _, _ in rows if (x := u[1]))
caption = ("Clean test performance, mean over five training seeds with the standard deviation as subscript. F1 uses a threshold of 0.5. "
           r"$^\dagger$ one seed. -- not run or not measured. On CTU-13, E-GraphSAGE is trained with class weights; the tabular models are unweighted unless stated. "
           f"NF-UNSW-NB15-v3 is close to saturated: every ROC-AUC there is at least {int(low * 1000) / 1000:.3f}.")
head = [r" & UNSW-NB15 & \multicolumn{3}{c}{NF-ToN-IoT-v3} & \multicolumn{3}{c}{CTU-13} \\",
        r"\cmidrule(lr){2-2}\cmidrule(lr){3-5}\cmidrule(lr){6-8}", row("Model", "F1", "F1", "ROC-AUC", "PR-AUC", "F1", "ROC-AUC", "PR-AUC")]
write("t2_baselines", caption, "l" + "r" * 7, head, body)
