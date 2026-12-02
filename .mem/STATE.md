# STATE — 2026-12-02 (E034/E035 implemented; next: deploy smokes when hosts free)
Branch main, sha 1cdaab9 + .mem edits · Phase: paper (figures next). Publishability: closers done → write (C&S).

## Just done (12-02)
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
E030 FULL on GPUserver2 (ends E030_DONE). chain E032 full → E033 → E034 smoke on GPUserver1 (pgrep -f queue_chain). runs_status.sh prints queues as "ended" while alive: check pgrep.
Host queue: GPUserver1 chain above, then E034 full after smoke check. GPUserver2 E030 → E035.

## Open for Pedro
- GPUserver1 disk (8.3 GB free 12-02). Other users' data: /home/gmartins 7.4 G + vsc-maddpgroutinggnn-* images + stopped container exciting_lumiere (6.8 G); /home/mchen unknown (needs sudo du); /home/goncalo 11 G — confirm owner. Own candidates: ~/.MathWorks/ServiceHost (4.5 G), ~/netslice-drl/results (2.8 G, if backed up), old gnn logs (≤478 M), results/E019_tab_*/E019_gnn_* (~470 M). E023 ckpts NEEDED (E033).
- After E030 on GPUserver2: `ssh GPUserver2 'cd ~/GNN-nids && GPU=0 scripts/container.sh run "rm -rf data/graphs/*"'` (hook blocks the agent).
- Delete results/E031/smoke/ on GPUserver2.

## Open problems
- Undiagnosed: ToN benign tail (K18); K16 novelty vs D'Amour et al.

## EXACT next step
`research-do status` → GPUserver1: when CHAIN_DONE, fetch E032/E033 and check E034 smoke F1(knn) ≥ .90 (logs/queue_E034_smoke.log) → `deploy E034` MODE=full; when E030_DONE on GPUserver2: `research-do deploy E035` (MODE=smoke, PR-AUC/recall@1%FPR ≥ .5). (1cdaab9 pushed to origin; `git pull` on the host first.)
