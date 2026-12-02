# STATE — 2026-12-01 (E029 analysed → D28 C4 per detector; next: paper-plan)
Branch main, sha af3c1cd + uncommitted .mem edits · Phase: Avenue #1 closers before paper-plan. Publishability verdict (strategy.md, 11-12): iterate; C&S. Model for next sessions: strongest (think phases).

## Just done (12-01)
- E029 analysed (reviewer used): converged (max Δ change .0086, white-box ≤ .0037), MLP host-ip G s45 .113 survives 100 steps / 3 restarts, GNN Δ_A rise ≤ .001 → SUPPORTED; K15/K19 updated (ToN attack noise ≈ .001; 3/5 seeds checked); A039 tried; D28 confirmed by Pedro (C4 per detector); eval cases recorded.

## Done 11-15
- E026 analysed → K19 (new), K15/K16/K18 scoped, A037 tried, A039 proposed.
  - K15 on ToN: PARTIAL. GNN ip joint = best single 5/5 (G ≤ .0006). MLP host-ip NOT subadditive: G .116 in s45, .028 in s43, S ≤ 0 in 1/5.
  - K16 on ToN: SUPPORTED (indicative): GNN Δ_A β.5 .001-.094 over training seeds vs attack noise ≤ .0004; small in absolute terms (4/5 ≤ .04).
  - New: injection > shaping on ToN GNN (reverse of CTU-13); MLP not deterministic on ToN; decoys backfire on XGB host-ip 5/5; host-window recall moves ≤ .01.
- E028 analysed → K17 extended, A035 tried, D26 recorded. MLP host-ip gain holds on unseen hosts (+.199, 5/5; ROC-AUC gap equal seen/unseen). XGB uninformative: no gain on the default split on any subset (+.017 unseen, +.018 all), literal kill rule fires.

## Active runs
None. E029 finished 11-16 00:02 server clock (E029_DONE), fetched 12-01 → .mem/results/E029.json (6 runs). GPUserver1 2.0 GB free (E027 ckpts deletable), GPUserver2 30 GB free (11-15). runs_status.sh prints queues as "ended" while alive: check pgrep.

## Decided 11-15 (D27)
- C3: XGB kill-rule firing read as uninformative; C3 kept, limitation stated (XGB evidence family-disjoint only). project.md updated.
- A039 active → E029 (card + PLANNED ledger row written, success criterion pre-set).
- .gitignore exception for `.mem/results/*.json` added (24 files, 8.3 MB, now untracked-visible; not committed).

## Open problems
1. Pedro to confirm D25 (ToN at 5% FPR, test-benign threshold). D28 confirmed 12-01.
2. Undiagnosed: ToN benign tail (K18); K16 novelty vs D'Amour et al.

## EXACT next step
1. (DONE) E029 deployed, finished, fetched 12-01 → .mem/results/E029.json (labels steps100_s4x, restarts3_s4x).
2. (DONE 12-01: analyze E029 → D28) next `research-think paper-plan` (paper.md C2-C4 rows stale; add K19, E028, E029 rows).
3. (DONE 12-01, sha 349f36b) .mem + .gitignore + E029.json committed, not pushed. Harness files (.claude/*, CLAUDE.md) still uncommitted.
4. Small TODOs: paper/figs/*.py scripts (none yet); E027 ckpts on GPUserver1 deletable if disk is needed.

## Read next
STATE + INDEX; E029 card; K15, K19; infra.md, runs.md; strategy.md (11-12 publishability table); paper.md.
