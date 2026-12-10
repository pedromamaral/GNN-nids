# STATE — 2026-12-10 (E035 analysed; E030 ensemble relaunched)
Branch main, sha 1cdaab9 + .mem edits · Phase: paper (figures next). Publishability: closers done → write (C&S).

## Just done (12-10)
- figures: F1-F5 scripts + PDFs in paper/figs (metadata-free, per Pedro; no co-author trailer on the figure commit). Tables T1-T6 also done (paper/figs/out/t*.tex). Found: CTU-13 has 36 features, not 44 (the paper must say so); Part 3 attack runs use UNWEIGHTED tabular models while F3 uses class-weighted ones (stated in captions).
- analyze E035 (reviewer-checked): P1 SUPPORTED, GNN ip does not beat MLP host-ip cw at L=1/3 (PR-AUC .843/.826 vs .930); K14 extended. Pedro OK'd fix + 1 relaunch of the E030 ensemble.
- analyze E034 (reviewer-checked): P1 SUPPORTED, k-NN graph does not help at L=2-3 (knn−none −.010..−.034, 20/20); K04 extended.
- fix tools/summarize_run.py (depths were averaged together); D34 (Pedro's decisions).

## Earlier (12-09)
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
GPUserver2: E030 ensemble transfer relaunched 12-10 ~16:52 with the memory fix (ee8be69; 20 unit tests pass): scripts/queue_E030_ens.sh, logs/queue_E030_ens.log, ends E030_ENS_DONE (smoke first: E030_ENS_SMOKE_FAILED if still OOM → stop, no more relaunches). GPUserver1 idle.

## Open for Pedro
- After the E030 ensemble question is settled on GPUserver2 (not before): `ssh GPUserver2 'cd ~/GNN-nids && GPU=0 scripts/container.sh run "rm -rf data/graphs/*"'` (hook blocks the agent).
- FYI: agent hand-edited generated .mem/results/E030.json on 12-09 (removed 2 junk run entries, set status), against the harness rule; no metric values changed.
- GPUserver1 disk (8.3 GB free 12-02). Other users' data: /home/gmartins 7.4 G + vsc-maddpgroutinggnn-* images + stopped container exciting_lumiere (6.8 G); /home/mchen unknown (needs sudo du); /home/goncalo 11 G — confirm owner. Own candidates: ~/.MathWorks/ServiceHost (4.5 G), ~/netslice-drl/results (2.8 G, if backed up), old gnn logs (≤478 M), results/E019_tab_*/E019_gnn_* (~470 M). E023 ckpts NEEDED (E033).
- Delete results/E031/smoke/ on GPUserver2.

## Open problems
- Undiagnosed: ToN benign tail (K18); K16 novelty vs D'Amour et al.

## EXACT next step
E030_ENS_DONE → fetch + finish E030 P2 (Δ_A per seed = max(white-box, gnn_s<seed> transfer), all 15 seeds incl. s49/s56, D34). Figures F1-F5 and tables T1-T6 done. Add E-ResGAT to F5 only after E030 P2.
