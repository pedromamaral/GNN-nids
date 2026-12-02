# STATE — 2026-12-02 (E031 accepted, D31; next: research-do implement E030)
Branch main, sha 0821625 + uncommitted .mem edits · Phase: paper (figures next). Publishability: closers done → write (C&S). Model for next sessions: strongest (think phases).

## Just done (12-02)
- ideate depth → D33: k-NN GNNs had 1 layer by code default (never decided). Registered E034 (A042, k-NN GCN+GAT L2/L3, UNSW, GPUserver1 after E032/E033) and E035 (A043, E-GraphSAGE ip L1/L3, CTU-13, GPUserver2 after E030). Cards + contracts written. Paper: state depth choice + sweep in Part 1/2 sections.
- implement E033 (sha 4ef63ac): queue_E033.sh, config-only; 10/10 E023 ckpts on GPUserver1. Deploy after E032 smoke.
- deploy E032 smoke on GPUserver1 (sha 769b3f4, pid 3193292, logs/queue_E032_smoke.log, ends E032_SMOKE_DONE); GPUserver1 now 47 GB free after Pedro cleanup. Check F1(knn) within .05 of .812, then MODE=full.
- ideate → D32: E032 (A040, ToN k-NN ablation 5 seeds) + E033 (A041, k-NN decomposition ε .15/.25 on E023 ckpts) cards with contracts; GPUserver1, after disk freed. P3 (A032) not run. Non-experiment gaps before writing: figs scripts (0/11), commit .mem/results/*.json, README/code availability, K16 vs D'Amour paragraph.
- analyze E031 (reviewer used): P1 MIXED (ens Δ_A β.5 .238/.504/.375 vs single median .463; no mean effect), P2 NOT MET (sd .133), G=0. FLAG: transfer from ensemble > white-box on robust seeds 42/49/55 → K16 revised (CV .39, ×11, 1/15 robust; lower bounds). K15 + E031, A036 tried, LEDGER row. Pedro accepted verdicts + D31 (K16 ×11 headline, F5 both attacks; E030 P2 on max(white, ensemble transfer)); eval cases recorded.
- deploy E030 FULL launched 12-02 18:05 server clock (pid 358805, logs/queue_E030.log, ends E030_DONE). Smoke earlier: pytest 13 passed; seed 42 test PR-AUC .889, recall@1%FPR .897, recall@.5 .739 (computed from scores.npz, not yet in results json) -> guardrail (>=.5) passed; early stop at epoch 20. Next: deploy E030 MODE=full.
- implement E030 (sha e7b97b9): E-ResGAT (src/models/eresgat.py, --model eresgat in 01/06), tests, scripts/queue_E030.sh (MODE=smoke|full). Untested: torch absent locally; first check = smoke on a server. Design choice (within card): attention keys/values from [h_u||e_uv] because node feats are constant.
- fetch E031 → .mem/results/E031.json (ens_42/47/52, steps100_ens42, restarts3_ens42). A malformed duplicate ens_42 record from a first summarize call was removed.
- deploy E031: queue_E031.sh launched on GPUserver2 12-02 00:12 server clock (pid 344567), log logs/queue_E031.log, ends E031_DONE.
- implement E031 (sha 5ec810e): ensemble detector in 08 behind --ensemble-checkpoints/--families, unit tests, scripts/queue_E031.sh. GPUserver2 pre-check OK (15 ckpts + scaler). Smoke OK on GPUserver2 (sha 5321c9f); results/E031/smoke/ can be deleted.
- ideate → D30: E030 (A034, E-ResGAT, 15 seeds, C2 + K16 replication) and E031 (A036, 3 disjoint 5-seed ensembles of E021 ckpts) cards written with pre-registered hypotheses and contracts (35 GPU-h total, both servers). LEDGER PLANNED rows added.
- paper-plan: .mem/paper.md rebuilt. Every claim (protocol, T2, C1a/b, C2, C3, C4 per detector, K16, operating-point X) maps to K#/E#/json → ready; no needed-for-paper avenues. 5 figures + 6 tables planned (paper/figs/*.py), outline in 10 sections. Kill rules 1-3 rechecked: none flips a claim. A034/A036 optional (stretch venue only).

## Done 12-01
- E029 analysed (reviewer used): converged (max Δ change .0086, white-box ≤ .0037), MLP host-ip G s45 .113 survives 100 steps / 3 restarts, GNN Δ_A rise ≤ .001 → SUPPORTED; K15/K19 updated (ToN attack noise ≈ .001; 3/5 seeds checked); A039 tried; D28 confirmed by Pedro (C4 per detector); eval cases recorded.

## Done 11-15
- E026 analysed → K19 (new), K15/K16/K18 scoped, A037 tried, A039 proposed.
  - K15 on ToN: PARTIAL. GNN ip joint = best single 5/5 (G ≤ .0006). MLP host-ip NOT subadditive: G .116 in s45, .028 in s43, S ≤ 0 in 1/5.
  - K16 on ToN: SUPPORTED (indicative): GNN Δ_A β.5 .001-.094 over training seeds vs attack noise ≤ .0004; small in absolute terms (4/5 ≤ .04).
  - New: injection > shaping on ToN GNN (reverse of CTU-13); MLP not deterministic on ToN; decoys backfire on XGB host-ip 5/5; host-window recall moves ≤ .01.
- E028 analysed → K17 extended, A035 tried, D26 recorded. MLP host-ip gain holds on unseen hosts (+.199, 5/5; ROC-AUC gap equal seen/unseen). XGB uninformative: no gain on the default split on any subset (+.017 unseen, +.018 all), literal kill rule fires.

## Active runs
E030 FULL on GPUserver2 (pid 358805, since 12-02 18:05 server clock, ends E030_DONE). E031 done + fetched. GPUserver1 2.0 GB free (E027 ckpts deletable), GPUserver2 30 GB free (12-02). runs_status.sh prints queues as "ended" while alive: check pgrep.

## Decided 11-15 (D27)
- C3: XGB kill-rule firing read as uninformative; C3 kept, limitation stated (XGB evidence family-disjoint only). project.md updated.
- A039 active → E029 (card + PLANNED ledger row written, success criterion pre-set).
- .gitignore exception for `.mem/results/*.json` added (24 files, 8.3 MB, now untracked-visible; not committed).

## Open for Pedro
- GPUserver1 12-02: 8.3 GB free after Pedro's rm. Other users (finished students): /home/gmartins 7.4 G (MADDPGRoutingGNN) + his devcontainer images vsc-maddpgroutinggnn-* (12.1 G each, likely shared layers) + stopped container exciting_lumiere (6.8 G); /home/mchen size unknown (drwxr-x---, needs sudo du). /home/goncalo 11 G is a different account (2020, ofdm) — confirm owner before deleting.
- GPUserver1 disk 3.4 GB free (100%). E023 ckpts are only 8.8 MB and are NEEDED by E033 (do not delete results/runs). Candidates (Pedro runs them): `rm -rf ~/.MathWorks/ServiceHost` (4.5 G, MATLAB service cache), `rm -rf ~/netslice-drl/results` (2.8 G, other project, only if backed up), `find ~/GNN-nids/logs -name 'gnn_pedroamaral_*.log' -mtime +14 -delete` (≤478 M), `rm -rf ~/GNN-nids/results/E019_tab_* ~/GNN-nids/results/E019_gnn_*` (~470 M, summarised in E019.json). Target ≥8 GB free before E032.
- After E031 finishes on GPUserver2: `ssh GPUserver2 'cd ~/GNN-nids && GPU=0 scripts/container.sh run "rm -rf data/graphs/*"'` (graph cache cleanup; hook blocks the agent from scripting it).

## Open problems
1. (closed) D25 confirmed 11-12 (decisions.md), D28 confirmed 12-01.
2. Undiagnosed: ToN benign tail (K18); K16 novelty vs D'Amour et al.

## EXACT next step
1. `research-do figures`: write paper/figs/{t1..t6,f1..f5}_*.py from .mem/results/*.json per paper.md table; first check each json has the per-seed fields the figure needs (E021 per-seed Δ_A, E019/E016 CIs, E023/E027 per-seed).
2. Then `research-paper-writer` with paper.md, project.md, conclusions.md, strategy.md + figs.
3. `research-think analyze E031` (strongest model); `research-do deploy E030` MODE=smoke (GPUserver2 free; implement done e7b97b9). Figures (step 1) can run in parallel.
4. Small: E027 ckpts on GPUserver1 deletable if disk is needed.

## Read next
STATE + INDEX; paper.md; results/*.json named there; codebase.md only if a script needs a loader.
