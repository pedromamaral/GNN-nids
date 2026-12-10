#!/usr/bin/env python3
"""Flows, attack share and feature count per split of one dataset (paper table T1), as a JSON of numeric leaves.

    python tools/dataset_stats.py nf-unsw-nb15-v3 results/protocol_stats/unsw.json
    python tools/dataset_stats.py ctu13 results/protocol_stats/ctu13.json

Same loaders, splits and feature lists as the experiments. NetFlow-v3 datasets also get the label counts per MIN_TTL value.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from data.ctu13 import CTU13_SPLITS, Ctu13Preprocessor, load_ctu13  # noqa: E402
from data.netflow_v3 import LABEL_COLUMN, NETFLOW_V3_DATASETS, TIME_COLUMN, feature_columns  # noqa: E402
from data.splits import chronological_split  # noqa: E402


def counts(y):
    return {"flows": int(len(y)), "malicious": int(np.sum(y)), "share": float(np.mean(y))}


def netflow(name):
    path = ROOT / "data/raw/netflow-v3" / NETFLOW_V3_DATASETS[name]
    header = pd.read_csv(path, nrows=0).columns.tolist()
    df = pd.read_csv(path, usecols=[TIME_COLUMN, LABEL_COLUMN, "MIN_TTL"])
    y = df[LABEL_COLUMN].to_numpy()[np.argsort(df[TIME_COLUMN].to_numpy(), kind="stable")]
    out = {"features": len(feature_columns(header)), "columns": len(header)}
    for split, idx in zip(("train", "validation", "test"), chronological_split(len(y))):
        out[split] = counts(y[idx])
    t = df.groupby("MIN_TTL")[LABEL_COLUMN].agg(["size", "sum"])
    out["min_ttl"] = {str(int(v)): {"flows": int(r["size"]), "malicious": int(r["sum"])} for v, r in t.iterrows() if r["size"] >= 1000}
    return out


def ctu13():
    out = {"features": None}
    for which, splits in CTU13_SPLITS.items():
        out[which] = {}
        for split, scenarios in splits.items():
            df = load_ctu13(str(ROOT / "data/raw/ctu13/CTU-13-Dataset"), scenarios)
            out[which][split] = counts(df[LABEL_COLUMN].to_numpy())
            out["features"] = out["features"] or int(Ctu13Preprocessor.raw_features(df.head(1000)).shape[1])
    return out


if __name__ == "__main__":
    name, target = sys.argv[1], Path(sys.argv[2])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(ctu13() if name == "ctu13" else netflow(name), indent=1))
    print("written", target)
