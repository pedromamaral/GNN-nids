#!/usr/bin/env python3
"""E028 (A035): seen-host vs unseen-host botnet flows on the default CTU-13 split (train 1-8, test 9/10/13).

E022's unseen-family split cannot be made host-disjoint: every infected host in its test captures is a bot host in
training. In the default split training infects only 147.32.84.165 (plus 63 flows of an external IP), while test
captures 9 and 10 infect nine further hosts (.191-.209). For each saved score source we compute PR-AUC / ROC-AUC on
  seen   = bot flows of hosts that are bot hosts in train + all benign test flows
  unseen = bot flows of hosts that are never bot hosts in train (internal 147.32.84.0/24) + all benign test flows
PR-AUC depends on prevalence, so the subsets are compared by the model gap (host-ip - plain) and by ROC-AUC.

Inputs: --gnn / --tab as in 07 (score dumps; same flows, labels checked against the raw files here).
Run inside the container (needs pandas + data/raw/ctu13).
    python experiments/09_host_disjoint.py --gnn ip=<npz> --gnn isolated=<npz> --tab plain_cw=<npz> --tab hostip_cw=<npz> --out results/E028.json
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from data.ctu13 import CTU13_RAW_SUBDIR, CTU13_SPLITS, load_ctu13  # noqa: E402
from data.netflow_v3 import DST_IP, SRC_IP, ipv4_to_int  # noqa: E402
import pandas as pd  # noqa: E402

_spec = importlib.util.spec_from_file_location("tf07", Path(__file__).with_name("07_threshold_free.py"))
tf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tf)

LAN_LO, LAN_HI = (147 << 24) | (32 << 16) | (84 << 8), (147 << 24) | (32 << 16) | (84 << 8) | 255


def infected_host(df):
    """Per bot flow the internal endpoint (147.32.84.x); -1 for non-bot flows and bot flows without one."""
    src, dst = df[SRC_IP].to_numpy(), df[DST_IP].to_numpy()
    in_lan = lambda a: (a >= LAN_LO) & (a <= LAN_HI)
    host = np.where(in_lan(src), src, np.where(in_lan(dst), dst, -1))
    return np.where(df["Label"].to_numpy() == 1, host, -1)


def bot_hosts(raw, scenarios):
    df = load_ctu13(raw, scenarios, with_endpoints=True)
    h = infected_host(df)
    ext = (df["Label"].to_numpy() == 1) & (h < 0)
    return {int(x): int((h == x).sum()) for x in np.unique(h[h >= 0])}, int(ext.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gnn", action="append", default=[], metavar="LABEL=NPZ")
    ap.add_argument("--tab", action="append", default=[], metavar="LABEL=NPZ")
    ap.add_argument("--raw", default=f"data/raw/{CTU13_RAW_SUBDIR}")
    ap.add_argument("--split", default="default", choices=sorted(CTU13_SPLITS))
    ap.add_argument("--out", type=Path, default=Path("results/E028.json"))
    a = ap.parse_args()
    split = CTU13_SPLITS[a.split]

    train_hosts, train_ext = bot_hosts(a.raw, split["train"])
    test = load_ctu13(a.raw, split["test"], with_endpoints=True)
    y_raw = test["Label"].to_numpy().astype(np.int64)
    host = infected_host(test)
    test_hosts = {int(x): int((host == x).sum()) for x in np.unique(host[host >= 0])}
    seen_set = set(train_hosts)
    seen = np.isin(host, list(seen_set)) & (host >= 0)
    unseen = (host >= 0) & ~seen
    other = (y_raw == 1) & (host < 0)
    benign = y_raw == 0
    ip = lambda x: ".".join(str((x >> s) & 255) for s in (24, 16, 8, 0))
    info = {"train_bot_hosts": {ip(h): n for h, n in train_hosts.items()}, "train_bot_flows_external": train_ext,
            "test_bot_hosts": {ip(h): {"flows": n, "seen_in_train": h in seen_set} for h, n in test_hosts.items()},
            "test_flows": int(len(y_raw)), "test_benign": int(benign.sum()), "test_bot_seen": int(seen.sum()),
            "test_bot_unseen": int(unseen.sum()), "test_bot_external_or_other": int(other.sum())}
    print(json.dumps(info, indent=1))

    models, y_val, y_test = {}, None, None
    for spec in a.gnn:
        label, path = spec.split("=", 1)
        for (lab, seed), d in tf.load_gnn(label, path).items():
            models[(lab, seed)] = {"val": d["val"]["score"], "test": d["test"]["score"]}
            y_val, y_test = d["val"]["y"], d["test"]["y"]
    for spec in a.tab:
        label, path = spec.split("=", 1)
        d, ys, _ = tf.load_tab(label, path)
        models.update(d)
        y_val = ys["validation"] if y_val is None else y_val
        y_test = ys["test"] if y_test is None else y_test
    if len(y_test) != len(y_raw) or int((y_test != y_raw).sum()):
        raise SystemExit(f"score dumps and raw test flows differ: {len(y_test)} vs {len(y_raw)}, "
                         f"{int((y_test != y_raw).sum()) if len(y_test) == len(y_raw) else 'n/a'} label mismatches")
    print("alignment: score-dump labels identical to raw test labels")

    subsets = {"all": np.ones(len(y_raw), bool), "seen": benign | seen, "unseen": benign | unseen}
    out = {"info": info, "metrics": {}, "gaps": {}}
    for sub, m in subsets.items():
        for (lab, seed), sc in sorted(models.items()):
            s, y = sc["test"][m], y_raw[m]
            out["metrics"].setdefault(sub, {}).setdefault(lab, {})[str(seed)] = {
                "pr_auc": tf.average_precision(y, s), "roc_auc": tf.roc_auc(y, s), "positives": int(y.sum())}
    labels = sorted({l for l, _ in models})
    seeds = sorted({s for _, s in models})
    for sub in subsets:
        for la in labels:
            for lb in labels:
                if la >= lb:
                    continue
                for met in ("pr_auc", "roc_auc"):
                    g = {s: out["metrics"][sub][la][str(s)][met] - out["metrics"][sub][lb][str(s)][met] for s in seeds}
                    out["gaps"][f"{sub}/{la}-{lb}/{met}"] = {"per_seed": g, "mean": float(np.mean(list(g.values()))),
                                                              "min_seed": float(min(g.values())), "max_seed": float(max(g.values()))}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1, default=float))
    print("seed-mean PR-AUC / ROC-AUC per subset:")
    for sub in subsets:
        for l in labels:
            pr = np.mean([out["metrics"][sub][l][str(s)]["pr_auc"] for s in seeds])
            ro = np.mean([out["metrics"][sub][l][str(s)]["roc_auc"] for s in seeds])
            print(f"  {sub:7s} {l:22s} PR-AUC {pr:.3f}  ROC-AUC {ro:.3f}")
    for k, g in out["gaps"].items():
        if k.endswith("pr_auc") and ("hostip" in k and "plain" in k):
            print(f"gap {k}: mean {g['mean']:+.3f} range [{g['min_seed']:+.3f},{g['max_seed']:+.3f}]")
    print(f"written {a.out}")


if __name__ == "__main__":
    main()
