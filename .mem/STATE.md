# STATE — 2026-11-10 (E025 analysed: saturation REFUTED, benign drift → E026 at 5% FPR)
Branch main, sha 27a3c03 (+ uncommitted: .mem edits, tools/summarize_run.py) · Phase: Avenue #1 closers before paper-plan. C1 structure half firm on UNSW (K05), K04 ablation now 5 seeds (E027); C2 negative (K11, K14); C3 closed (K17); C4 'separate suffices' (K15, CTU-13 only); seed lottery (K16, CTU-13 only); ToN Part 3 not evaluable at 1% FPR (K18).

## Just done (this session)
- deploy E025 (smoke 11-05, full run 11-07, 5/5 seeds), fetch (.mem/results/E025.json, 109 metrics/seed).
- analyze E025 → saturation hypothesis REFUTED, drifted benign tail SUPPORTED (K18 rewritten). GNN-ip logit recall@1%FPR .000-.076 (no ties); recall@5%FPR ≥.43 for all 4 detectors in 5/5 seeds; val-1% thresholds realise 4-7% test FPR on GNN/MLP.
- D25: E026 = E024 grid at 5% FPR on logits (branch 2 of the D23 rule). Pedro has not yet confirmed D25 explicitly.
- Files: E025 card, E026 card (new), LEDGER E025/E026, avenues A037, conclusions K18, decisions D25, runs.md.
- tools/summarize_run.py: clean_op.json cap raised 40 → 5000 (the first fetch dropped GNN-ip and XGB-plain metrics). Uncommitted.

## Active runs
None (E026 finished 11-14, not fetched). Both GPUs idle (11-10). runs_status.sh wrongly prints queues as "ended" while alive — check pgrep.

## Open problem
Do K15/K16 replicate on ToN at 5% FPR (E026)? What is the ToN benign tail (few hosts, a time block, label noise)? Not diagnosed; matters for how K18 is worded in the paper. Is K16 novel given underspecification (D'Amour et al.)?
## EXACT next step
1. Commit + push (.mem, tools/summarize_run.py) when Pedro asks.
2. E026 IMPLEMENTED 11-12 (sha 76808ba: 08 `--target-fpr`, scripts/queue_E026.sh; D25 confirmed by Pedro). Smoke OK 11-12 on GPUserver1 (reproduces the E025 smoke operating point). DEPLOYED 11-12 15:52 server clock on GPUserver1 (queue_E026.sh, log logs/queue_E026.log, ends E026_DONE, ~6 GPU-h est.). FINISHED 11-14 (E026_DONE, 5/5 seeds, results/E026/seed_<s>/<ts>/summary.csv on GPUserver1). FETCHED 11-15 -> .mem/results/E026.json; clean recall check passed (GNN .437-.481 vs E025 .44-.48). Next: `research-think analyze E026` (decision rules in the card), then `research-think analyze E028` → fetch → `research-think analyze E026`.
3. E027 IMPLEMENTED 11-10 (sha 304cf53, scripts/queue_E027.sh, smoke OK, pushed + pulled on GPUserver1; ckpts all there). FINISHED 11-12 (E027_DONE; results/graph_ablation/E027/<ts>/graph_ablation.csv + window_counts.npz on GPUserver1). FETCHED 11-12 -> .mem/results/E027.json (10 ckpts × knn/none/random, per training seed; random = mean of 3 draws) and E023.json extended with the 10 per-seed decomposition dirs (attack seeds averaged; ncr_global/ncr_malicious). summarize_run.py: graph_ablation key now includes training_seed, new decomposition.csv spec (uncommitted). ANALYSED 11-12: SUPPORTED (K04 rewritten: edges cost F1, −.020 GCN / −.008 GAT, 5/5; K05: per-seed adaptive gain ≤.0045, churn 5 seeds). A038 → tried. C1 is closed for UNSW (+ E023 per-seed decomposition.csv/churn), then `research-think analyze E027`.
4. A035: NOT feasible as a filter on E022 (every unseen-split test bot host is a train bot host; see A035 line). Redesign proposed 11-12, CONFIRMED by Pedro 11-14, run as E028 (sha 674c4a6, fetched .mem/results/E028.json, card E028; XGB unseen gap +.017 vs MLP +.199 → `research-think analyze E028`): default split, seen-host (.165) vs unseen-host (.191-.209) bots in test 9/10, from saved E016/E018 scores (existence on GPUserver2 not yet checked), as E028. E022 CIs: DONE 11-12 (07 --pairs sha 658702f; K17 + E022 card updated).
5. `research-think paper-plan` (paper.md stale: F1 row says ablation needs A015, but E023 did not run it). 

## Read next
STATE + INDEX; E026 card, E025 card, K18, D25, K15, K16. For C1: E027 card, K04, K05, D24.
