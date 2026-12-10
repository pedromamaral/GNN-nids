"""T1: datasets, splits, features and the TTL artefact. E002 (NetFlow-v3 counts), E011 (CTU-13 counts)."""
from tablib import *

unsw, ton, ctu = run("E002", "stats_unsw"), run("E002", "stats_ton"), run("E011", "stats_ctu13")
CHRONO = "time, 60/20/20"
rows = [("NF-UNSW-NB15-v3", unsw, "", CHRONO), ("NF-ToN-IoT-v3", ton, "", CHRONO),
        ("CTU-13, default", ctu, "default/", "scenarios 1--8 / 11, 12 / 9, 10, 13"),
        ("CTU-13, unseen families", ctu, "unseen/", "scenarios 1--5, 9, 10, 13 / 11 / 6, 7, 8, 12")]


def cell(d, p, split):
    return f"{d[f'{p}{split}/flows'] / 1e6:.2f}\\,M ({100 * d[f'{p}{split}/share']:.1f}\\%)"


body = [row(n, str(int(d["features"])), how, *(cell(d, p, s) for s in ("train", "validation", "test"))) for n, d, p, how in rows]
ttl = lambda v, k: int(unsw[f"min_ttl/{v}/{k}"])
big = lambda x: f"{x:,}".replace(",", "{,}")
total = sum(int(unsw[f"{s}/malicious"]) for s in ("train", "validation", "test"))
caption = ("Datasets and splits. Each split cell gives the number of flows and, in parentheses, the share of malicious flows. "
           "IP addresses, ports, timestamps, the DNS query identifier and TTL are never used as features. "
           f"TTL is a testbed artefact: in NF-UNSW-NB15-v3, none of the {big(ttl(31, 'flows'))} flows with a minimum TTL of 31 is malicious, "
           f"while {big(ttl(62, 'malicious') + ttl(254, 'malicious'))} of the {big(ttl(62, 'flows') + ttl(254, 'flows'))} flows with 62 or 254 are, "
           f"which is {100 * (ttl(62, 'malicious') + ttl(254, 'malicious')) / total:.1f}\\% of all malicious flows.")
write("t1_protocol", caption, "lrlrrr", [row("Dataset", "Features", "Split (train / validation / test)", "Train", "Validation", "Test")], body)
