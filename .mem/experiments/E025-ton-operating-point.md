# E025 ToN operating-point diagnostic for Part 3 (A037, D23)
Status: DONE, analysed 2026-11-10 (run 11-07, sha 27a3c03, GPUserver1). Saturation hypothesis REFUTED; drifted benign tail SUPPORTED → E026 at 5% FPR (D25). Serves C4 generality, K15/K16 (unblocks the ToN Part 3 rerun after K18).
## Hypothesis
The E024 floor (clean recall@1%FPR GNN ≤.08, MLP ≈0) is mainly float32 sigmoid saturation: ≥1% of test benign flows tie at p≈1.0. Ranking on logits gives GNN-ip recall@1%FPR ≥.3. Alternative: a genuinely drifted benign tail (K10/K11), so the logit recall@1%FPR also stays <.3.
## Change
- Clean scoring only (no attack), no retraining: E019 GNN-ip ckpts and E024 MLP host-ip / XGB host-ip / XGB plain caches (results/E024_models/seed_s), seeds 42-46, ToN test + val.
- Per detector and seed, report:
  - (i) fraction of test benign flows with p ≥ 1−1e-7 (ties);
  - (ii) recall at 1% and 5% FPR with thresholds on logits / XGB margins, set on TEST benign;
  - (iii) the same with thresholds set on VAL benign, plus the realised test FPR;
  - (iv) recall at a val-set threshold matched to clean recall .9.
- Fix in 08 (needed for the rerun anyway): score with logits; `>=` in both tally and clean_stats.
## Config
Small script or 08 `--clean-only` flag; GPUserver1; ~1 GPU-h. Output clean_op.json per seed → summarize_run → .mem/results/E025.json.
## Success criterion / decision rule
- GNN-ip logit recall@1%FPR (test-benign threshold) ≥.3 in ≥4/5 seeds → saturation: rerun E024 grid at 1% FPR on logits (E026, ~6 GPU-h); the CTU-13 setting stays comparable.
- Otherwise, if recall@5%FPR or the matched-recall point is ≥.3 → rerun there, labelled as a different operating point from CTU-13.
- Otherwise → ToN Part 3 is not evaluable at low FPR; report it as a limitation (no generality claim for K15/K16).
- Val-benign thresholds with realised test FPR ≫ target → record as a drift caveat (K10).
## Implementation (2026-11-05)
- 08: `--clean-only` (NetFlow-v3 only; writes clean_op.json, no attack) and `--score-space {prob,logit}` (default prob = E017-E024 unchanged). Detectors get `use_logit` (MLP/GNN logits, XGB `output_margin`); logit mode: thr_logit = thr, half = 0. `>=` now in clean_stats too (was `>`; only differs on exact ties). `clean_operating_points()` computes (i)-(iv) plus the E024 prob-space point for reference. `load_test(part="val")`.
- Queue: scripts/queue_E025.sh (SMOKE=1 -> seed 42, 2 chunks -> results/E025_smoke). Out: results/E025/seed_s/clean_op.json. tools/summarize_run.py reads clean_op.json.
- Smoke passed 11-05. Reuses E024_models/seed_s caches (must still be on GPUserver1).
## Results (.mem/results/E025.json, 5 training seeds 42-46, 109 metrics/seed; same test flows for all seeds)
| detector | benign ties p≥1−1e-7 | recall@1%FPR logit (test thr) | recall@5%FPR (test thr) | val-1% thr → test FPR | val-recall-.9 thr → test recall / FPR |
|---|---|---|---|---|---|
| GNN ip | 0 | .000-.076 (= prob space) | .437-.481 | .043-.067 | .58-.98 / .062-.138 |
| MLP host-ip | .013-.014 | .000 (thr 26-83 logits) | .484-.682 | .043-.061 | .92-.99 / .079-.092 |
| XGB host-ip | 0 | .056-.124 | .429-.701 | .0010-.0035 | .15-.75 / .021-.054 |
| XGB plain | 0 | .160-.192 | .820-.824 | .008-.015 | .58-.69 / .036-.041 |
## Interpretation
- Saturation is not the cause. GNN ip has no ties and its logit recall@1%FPR equals the prob-space value in 5/5 seeds (0/5 ≥ .3). MLP does saturate (1.3% benign ties) but ranking on logits still gives recall 0: the top 1% of test benign flows score above all malicious flows.
- Cause = a benign tail in the test period that the models score as attack (drift, K10): thresholds set on val benign at 1% realise 4-7% test FPR for GNN and MLP, and only .1-.35% for XGB host-ip (opposite direction); plain XGB stays near target (.8-1.5%).
- Rule branch 2 applies: recall@5%FPR ≥ .3 for all 4 detectors in 5/5 seeds. E024's floor reproduced exactly (consistency check).
- Not diagnosed: whether the tail is a few hosts / one time block or label noise. Flows are not independent, so quantiles may be driven by few hosts. XGB host-ip recall@5% varies .43-.70 over seeds (steep score region), unlike its usual seed noise.
- Caveat for E026: clean recall .44-.48 (GNN) caps attack deltas at about half of CTU-13's headroom (.92); report relative drops too.
## Verdict
H (saturation) REFUTED; alternative (drifted benign tail) SUPPORTED, high confidence for the 4 detectors tested. ToN Part 3 is not evaluable at 1% FPR; E026 runs at 5% FPR on logits, labelled as a different operating point.
