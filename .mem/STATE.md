# STATE — 2026-12-09 (E030/E032/E033 analysed; E034 full + E035 smoke running)
Branch main, sha 1cdaab9 + .mem edits · Phase: paper (figures next). Publishability: closers done → write (C&S).

## Just done (12-09)
- analyze E030/E032/E033 (reviewer-checked): E032 P1 SUPPORTED (ToN knn−none −.001..−.002, K04 revised: random does not collapse on ToN, mechanism UNSW-only). E033 P1 SUPPORTED (ε.15/.25 structure ≤.0035, adaptive ≤.0056; K05 → ε ≤ .25). E030 P1 SUPPORTED (E-ResGAT .820 < MLP host-ip .930); P2 INCONCLUSIVE (D31 ensemble transfer never queued; white-box CV .47 but ρ .89 with clean recall). Eval-case lines pending Pedro's OK.
- fetch: E030 07 step had crashed (label bugs, fixed 1091fe2/74cc6be, also in queue_E035.sh) → rerun alone (relaunch 2/2). Results committed.
- deploy E034 FULL (GPUserver1, logs/queue_E034.log) and E035 SMOKE (GPUserver2, logs/queue_E035_smoke.log), 12-09.

## Earlier (12-02)
- implement E034 + E035 (sha 1cdaab9): scripts/queue_E034.sh (UNSW GCN/GAT k=5 L2/L3 ×5 seeds → 06; GPUserver1) and scripts/queue_E035.sh (CTU-13 E-GraphSAGE ip cwbal L1/L3 ×5 → 06 scores → 07 vs E018 cw tabular; GPUserver2). Config-only, MODE=smoke|full, untested (no torch locally). E035 L1 ckpts tracked in results/E035_ckpts_L1.txt (L1 dirs untagged).
- ideate depth → D33: k-NN GNNs had L=1 by code default. E034 (A042) + E035 (A043) cards with contracts. Paper: state depth choice + sweep in Part 1/2.
- E032 smoke passed (F1 knn .812 vs ref .812). Launched chain on GPUserver1 12-02 20:20 server clock: logs/queue_chain_E032_E034.sh (pid 3200770) = E032 full → E033 full → E034 smoke; logs logs/queue_E032.log / queue_E033.log / queue_E034_smoke.log, chain ends CHAIN_DONE.
- implement E033 (sha 4ef63ac): queue_E033.sh, 10/10 E023 ckpts on GPUserver1.
- D32: E032 (A040, ToN k-NN ablation) + E033 (A041, decomposition ε .15/.25). Non-experiment gaps before writing: figs scripts (0/11), commit .mem/results/*.json, README/code availability, K16 vs D'Amour paragraph.
- analyze E031 → K16 revised (CV .39, ×11, 1/15 robust; lower bounds), D31 accepted (K16 ×11 headline, F5 both attacks; E030 P2 on max(white, ensemble transfer)).
- deploy E030 FULL on GPUserver2 12-02 18:05 server clock (pid 358805, logs/queue_E030.log, ends E030_DONE). Smoke passed guardrail (PR-AUC .889, recall@1%FPR .897).
- paper-plan: .mem/paper.md — every claim maps to K#/E#/json; 5 figures + 6 tables planned (paper/figs/*.py).

## Earlier (details in LEDGER/conclusions)
- 12-01 E029 → SUPPORTED, D28 (C4 per detector). 11-15 E026 → K19, K15/K16/K18 scoped; E028 → K17, D26; D27 (C3 kept, XGB limitation).

## Active runs
E034 FULL on GPUserver1 (logs/queue_E034.log, ends E034_DONE; launched 12-09 21:59). E035 SMOKE on GPUserver2 (logs/queue_E035_smoke.log, ends E035_SMOKE_DONE; 12-09 22:25). Done: E030 full, E032 full, E033 full, E034 smoke (F1 knn .961 pass). runs_status.sh prints "ended" while alive: check `ps -ef | grep [q]ueue_E03`.
Host queue: GPUserver2 E035 full after smoke check (PR-AUC, recall@1%FPR ≥ .5).

## Open for Pedro
- E030 P2: run the missing D31 ensemble-transfer cells (3 runs, 08 --ensemble-checkpoints, GPUserver2 after E035; ~budget left in E030+E031 35 GPU-h) and/or pre-register a matched-recall / recall-residualised Δ_A (pre-reg edit). Also: E-ResGAT s49/s56 near-degenerate (PR-AUC .47/.41) — keep or report as is?
- Accept/correct verdicts E030 P1/P2, E032 P1, E033 P1 → then append eval-cases.md lines.
- E030.json has 2 stale entries (seed_56/20261203_090315 'missing', E030_gnn_ip 'incomplete') from a bad first fetch call; hook blocked rm. Delete those 2 runs from .mem/results/E030.json by hand.
- E030 07_threshold_free.py crashed (KeyError ('ip',42), line 209: no results/E030_threshold_free.json) → P1 (C2 verdict) has no bootstrap; ensembles (D31, P2 max rule) not in queue_E030.sh. Needs implement/fix before analyze E030 P1/P2.
- GPUserver1 disk (8.3 GB free 12-02). Other users' data: /home/gmartins 7.4 G + vsc-maddpgroutinggnn-* images + stopped container exciting_lumiere (6.8 G); /home/mchen unknown (needs sudo du); /home/goncalo 11 G — confirm owner. Own candidates: ~/.MathWorks/ServiceHost (4.5 G), ~/netslice-drl/results (2.8 G, if backed up), old gnn logs (≤478 M), results/E019_tab_*/E019_gnn_* (~470 M). E023 ckpts NEEDED (E033).
- After E030 on GPUserver2: `ssh GPUserver2 'cd ~/GNN-nids && GPU=0 scripts/container.sh run "rm -rf data/graphs/*"'` (hook blocks the agent).
- Delete results/E031/smoke/ on GPUserver2.

## Open problems
- Undiagnosed: ToN benign tail (K18); K16 novelty vs D'Amour et al.

## EXACT next step
Pedro decides E030 P2 follow-up (Open for Pedro). Then `research-do status`: E035_SMOKE_DONE → check PR-AUC/recall@1%FPR ≥ .5 in results/E035/smoke → deploy E035 full; E034_DONE → fetch + analyze E034.
