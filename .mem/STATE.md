# STATE — 2026-11-15 (E026 + E028 analysed; all closers analysed, .mem uncommitted)
Branch main, sha af3c1cd + uncommitted .mem edits · Phase: Avenue #1 closers before paper-plan. Publishability verdict (strategy.md, 11-12): iterate; C&S. Model for next sessions: strongest (think phases).

## Just done (11-15)
- E026 analysed → K19 (new), K15/K16/K18 scoped, A037 tried, A039 proposed.
  - K15 on ToN: PARTIAL. GNN ip joint = best single 5/5 (G ≤ .0006). MLP host-ip NOT subadditive: G .116 in s45, .028 in s43, S ≤ 0 in 1/5.
  - K16 on ToN: SUPPORTED (indicative): GNN Δ_A β.5 .001-.094 over training seeds vs attack noise ≤ .0004; small in absolute terms (4/5 ≤ .04).
  - New: injection > shaping on ToN GNN (reverse of CTU-13); MLP not deterministic on ToN; decoys backfire on XGB host-ip 5/5; host-window recall moves ≤ .01.
- E028 analysed → K17 extended, A035 tried, D26 recorded. MLP host-ip gain holds on unseen hosts (+.199, 5/5; ROC-AUC gap equal seen/unseen). XGB uninformative: no gain on the default split on any subset (+.017 unseen, +.018 all), literal kill rule fires.

## Active runs
None. GPUserver1 4.9 GB free, GPUserver2 30 GB free. runs_status.sh prints queues as "ended" while alive: check pgrep.

## Decided 11-15 (D27)
- C3: XGB kill-rule firing read as uninformative; C3 kept, limitation stated (XGB evidence family-disjoint only). project.md updated.
- A039 active → E029 (card + PLANNED ledger row written, success criterion pre-set).
- .gitignore exception for `.mem/results/*.json` added (24 files, 8.3 MB, now untracked-visible; not committed).

## Open problems
1. C4 wording waits for E029 (future D28): if the MLP joint gain in s45 survives → per-detector statement; if not → "separate evaluation suffices" stays and K19(b) is withdrawn. Then edit project.md / strategy.md / paper.md.
2. Undiagnosed: ToN benign tail (K18); K16 novelty vs D'Amour et al.

## EXACT next step
1. `research-do implement E029` (cheaper model): scripts/queue_E029.sh only = queue_E026.sh with seeds 43/45/46, attack seed 0, β .5, variants `--steps 100` and `--steps 30 --restarts 3`; smoke, push, run on GPUserver1 (4.9 GB free: check disk) or GPUserver2.
2. `research-think analyze E029` → D28 (C4 wording) → `research-think paper-plan` (paper.md C2-C4 rows stale; add K19 and E028 rows).
3. Commit .mem + .gitignore + .mem/results/*.json when Pedro asks.
4. Small TODOs: paper/figs/*.py scripts (none yet); E027 ckpts on GPUserver1 deletable if disk is needed.

## Read next
STATE + INDEX; E029 card; K15, K19; infra.md, runs.md; strategy.md (11-12 publishability table); paper.md.
