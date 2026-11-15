# STATE — 2026-11-15 (E027 analysed; E026 + E028 fetched, NOT analysed)
Branch main, sha 783c8a4, tree clean · Phase: Avenue #1 closers before paper-plan. Publishability verdict (strategy.md, 11-12): iterate; C&S after E026, E028/A035. Model for next sessions: strongest (think phases).

## Just done (11-12 to 11-15)
- E027 (A038): knn − none = −.020 GCN / −.008 GAT in 5/5 seeds → SUPPORTED; K04 rewritten (edges cost F1), K05 per-seed adaptive gain ≤.0045, churn 11-27% malicious. C1 closed on UNSW.
- E022 CIs (07 --pairs, sha 658702f) → K17: host-ip − plain +.552 XGB / +.367 MLP, CIs exclude 0; GNN ip ≈ plain/isolated (CI ∋ 0).
- A035 as a filter on E022 infeasible (every unseen-split test bot host is a train bot host). Redesign confirmed by Pedro → E028 (sha 674c4a6) on the default split, seen host .165 vs 9 unseen hosts .191-.209.
- E026 (ToN Part 3, 5% FPR on logits, D25 confirmed): implemented (sha 76808ba, 08 --target-fpr), smoke OK, ran 11-12→11-14, fetched 11-15; clean recall GNN .437-.481 (E025 .44-.48), check passed.
- tools/summarize_run.py: graph_ablation keyed by training_seed, decomposition.csv spec, CI pairs kept (sha be41e82).
- .mem/results/*.json is gitignored (results/ rule): results live only on this laptop. Pedro has not decided on an exception.

## Active runs
None. GPUserver1 4.9 GB free, GPUserver2 30 GB free. runs_status.sh prints queues as "ended" while alive: check pgrep.

## Results awaiting analysis (raw only, no verdict)
- E026: .mem/results/E026.json (5 seeds × 732 metrics). Card rules: K15 replicated if G ≥ .03 in ≤1/5 seeds on GNN ip and S ≤ 0 on MLP host-ip in ≥4/5; refuted if G ≥ .03 in ≥3/5. K16 replicated if training-seed range of Δ_A (β .5) ≥ 5× attack-seed noise, refuted if within 2×.
- E028: .mem/results/E028.json. Unseen-host PR-AUC gap host-ip − plain: MLP +.199 (5/5 ≥ .10), XGB +.017 (< .10 kill rule, but XGB gap on the whole default split is already +.018). Card: E028-host-disjoint.md.

## Open problem
Does C3 survive A035: MLP yes, XGB no on a split where XGB has little gain anyway; how to word it (seen family/unseen host vs E022 unseen family/seen host; no cell is both). Do K15/K16 replicate on ToN? ToN benign tail undiagnosed (K18). Is K16 novel given D'Amour et al.?

## EXACT next step
1. `research-think analyze E026` (strongest model), then `research-think analyze E028`.
2. Pedro: decide whether `.mem/results/*.json` get a gitignore exception (backup).
3. `research-do implement` for any follow-up from the analyses (e.g. ToN benign-tail diagnosis), else `research-think paper-plan` (paper.md C2-C4 rows stale: F3/F4 say OPEN/not started, GNN 1 seed; C1 rows now data-in-hand).
4. Small TODOs: paper/figs/*.py scripts (none yet); checkpoints for E027 can be deleted from GPUserver1 only if disk is needed (E023/E027 ckpts live in results/runs).

## Read next
STATE + INDEX; E026 card + K15, K16, K18, D25; E028 card + K17, A035; strategy.md (11-12 publishability table).
