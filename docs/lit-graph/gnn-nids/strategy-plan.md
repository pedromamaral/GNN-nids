# Strategy plan — gnn-nids (GNN adversarial NIDS)

<!-- DIGEST START -->
- 2026-12-11 · topic gnn-nids · status: revision 2 · chosen: AVENUE #1 (write and submit now); next: AVENUE #5, gated by a kill experiment after submission
- Verdict: PUBLISHABLE in Computers & Security, no experiment missing. Freeze experiments; the bottleneck is writing.
- RQ: under a chronological split, hidden identity, same-split host-context controls, ≥5 seeds and threshold-free metrics, which reported benefits of GNN-NIDS (graph, topology, robustness) survive?
- C1 k-NN flow graphs are redundant (UNSW L=1-3, ToN L=1); rewiring under attack is inconsequential (UNSW only, ε ≤ .25)
- C2 endpoint GNNs do not exceed the best tabular model with host context on PR-AUC (ToN, CTU-13; 2nd GNN and L=1-3 on CTU-13)
- C3 host context (MLP) transfers to unseen families and hosts; the GNN's gain transfers only to unseen hosts of seen families
- C4 for the GNN, the joint attack adds little over the best single one at equal budget (G ≥ .03: 1/15 CTU-13, 0/5 ToN); per detector, not universal
- C5 E-GraphSAGE shaping robustness is a training-seed lottery (CTU-13 ×11, CV .39, lower bounds); no tested clean metric reliably predicts it. E-ResGAT: inconclusive (E030 P2 MIXED)
- Exact wording, captions, limitations: .mem/paper-text.md (authoritative over this file)
- Gaps addressed: G1 (C1), G5 (C2, C3), G2+G3 (C4), G6 (C5). G4 left open, see AVENUE #2.
- Novelty (one line): to our knowledge, the first same-protocol audit of supervised flow-level GNN-NIDS separating graph, host context and seed effects in both detection and robustness.
- Novelty threats new since rev 1: Filardo arXiv 2606.24219 (multi-seed robustness, non-graph NIDS) → never "first seed variance in NIDS"; Maganti arXiv 2604.19514 (Bitcoin fraud: tabular RF beats GNNs, shuffled edges beat real ones, 10 seeds) → the "graph does not help under drift" pattern is known in a neighbouring domain; Venturi et al., CEUR Vol-3488 paper 29 (temporal evaluation of E-GraphSAGE on CTU-13 + ToN-IoT) → must cite as prior GNN-NIDS evaluation critique
- Supports C2: ST-GAT arXiv 2611.19109 beats a per-flow RF by 14 points, but a window-pooled MLP closes most of that gap (read as a summary: verify)
- Target venue: Computers & Security, subscription route (no budget for an APC: confirm in the guide for authors). Stretch ACSAC/RAID: not recommended now (E030 did not replicate C5).
- Baselines: ToN XGB+host(IP:port) PR-AUC .954 vs GNN .903 (E019) · CTU-13 class-weighted MLP+host .929 vs GNN .855 (E018) · CTU-13 unseen families XGB+host .670 vs GNN .129 (E022). Literature numbers use other splits: not comparable.
- Data in hand: NetFlow-v3 (https://staff.itee.uq.edu.au/marius/NIDS_datasets/) · CTU-13 (https://www.stratosphereips.org/datasets-ctu13)
- Kill experiment, AVENUE #5 (after submission): 5 adversarially trained E-GraphSAGE seeds on CTU-13, stronger of white-box and transfer. CV(Δ_A) < .3 and max Δ_A ≤ .10 → the defence removes the lottery (recommendation paper). CV ≥ .3 → extend to 15 seeds (audit paper). CV < .3 and max > .10 → pivot/stop.
- Kill experiment, AVENUE #2: already failed on CTU-13 from existing data (headroom, section 4). Do not start as scoped.
- Do-not-pursue: AVENUE #2 as scoped · AVENUE #3 (A014) · k-NN edge attacks (A007) · 4th dataset (A021) unless a reviewer asks · neighbour-aggregate XGB (A027) · stealthy decoys (A032) · new seeds or architectures to rescue C5 before submission
- Constraints: 2× shared RTX 2080 Ti 11 GB, nearly full disks, no local runs, one person part-time, no funding, 5 seeds per claim.
<!-- DIGEST END -->

## 1. Executive summary
Stop experimenting and write. Every closer listed in rev 1 is done and no result changes the verdict: the paper is publishable in Computers & Security as an evaluation-methodology paper. More experiments now would add less than they delay.

Two things change for what comes next. First, AVENUE #2 (defend against injection) is undercut by our own results: on CTU-13 an attacker denied injection loses almost nothing, because shaping is already at least as strong. Second, a better follow-up has appeared, AVENUE #5: test whether published GNN-NIDS defences survive training-seed variance. The closest defence paper reports no repeated training runs and tests no feature attack.

## 2. Lab conditions used
- Compute: GPUserver1/2, one RTX 2080 Ti 11 GB each, shared; both idle on 2026-12-11; disks nearly full (.mem/infra.md). lab-profile.md lists one server for other lines.
- People: Pedro, part-time, with Claude Code. João's MSc code is the origin: reuse and authorship not yet agreed.
- Money: none. Use subscription venues; no APC.
- Time: no deadline stated. Teaching load unknown, so dates below are proposals.

## 3. Feasibility matrix
| id | avenue | equip | compute | data | expertise | budget | time | verdict |
|---|---|---|---|---|---|---|---|---|
| AVENUE #1 | methodology paper, C1-C5 | ✅ | ✅ none left | ✅ | ✅ | ✅ | ✅ | GREEN |
| AVENUE #5 (new, A044) | do adversarially trained GNN-NIDS survive seed variance? | ✅ | 🟡 ~10 GPU-h to the kill, ~25-40 in all (estimates) | ✅ | ✅ | ✅ | 🟡 ~1 week code | GREEN after submission |
| AVENUE #6 (new, A045) | operating points under drift: diagnose the ToN benign tail, recalibrate thresholds | ✅ | ✅ CPU | 🟡 per-flow scores may need re-scoring | ✅ | ✅ | ✅ | YELLOW: novelty not reviewed (crowded field) |
| AVENUE #2 (A013) | robust aggregation/construction against injection | ✅ | ✅ | ✅ | ✅ | ✅ | 🟡 | YELLOW: ToN only, see section 4 |
| AVENUE #3 (A014) | standalone k-NN paper | – | – | – | – | – | – | RED (pre-empted, folded into C1) |
| AVENUE #4 | CTU-13 cross-scenario | – | – | – | – | – | – | DONE (E022) |

## 4. Why AVENUE #2 drops: headroom from E021/E026 (β = .5)
A perfect injection defence leaves the attacker with shaping, so it can recover at most (joint loss − shaping loss). Assumes the defence leaves the shaping loss unchanged.
| dataset | detector | seeds | shaping | injection | max recoverable: mean (max seed) |
|---|---|---|---|---|---|
| CTU-13 | E-GraphSAGE | 15 | .388 | .123 | .017 (.148) |
| CTU-13 | MLP + host | 15 | .539 | .180 | .002 (.018) |
| ToN | E-GraphSAGE | 5 | .030 | .112 | .089 (.167) |
| ToN | MLP + host | 5 | .068 | .184 | .145 (.242) |

So it is worth something only on ToN, at 5% FPR and n = 5. CTU-13 uses white-box losses, which are lower bounds on shaping; stronger shaping would shrink the headroom further. This table can also go in the paper's discussion: defending the graph alone protects little when features are attackable.

## 5. Open-source unlocks
None needed for AVENUE #1. AVENUE #5 re-implements the augmentation of Galli et al. (https://arxiv.org/abs/2608.24454); no public code was found or verified. Ship code and configs, not data.

## 6. Strategic ranking (F .3 · I .3 · S .2 · T .2)
| rank | option | F | I | S | T | score | role |
|---|---|---|---|---|---|---|---|
| 1 | AVENUE #1: write, submit to C&S | 5 | 4 | 4 | 5 | 4.5 | safe bet |
| 2 | AVENUE #5: seed audit of defences | 4 | 4 | 5 | 3 | 4.0 | strategic play |
| 3 | AVENUE #6: operating points under drift | 4 | 3 | 4 | 4 | 3.7 | alternative, after a literature check |
| 4 | AVENUE #2: injection defence | 4 | 2 | 3 | 3 | 3.0 | park |
No moonshot: one part-time person and no funding do not support one.

## 7. Recommended plans
### RECOMMENDED AVENUE #1: Pitfalls in evaluating graph-based NIDS
- Feasibility: GREEN. Have: all results, F1-F5, T1-T6, captions, limitations. Acquire: nothing.
- Lead with C2/C3 (strongest). Then C4 and C5 as robustness pitfalls, C1 as the k-NN case. End with the checklist.
- M1 (week 1): decide the blockers below; draft Protocol and Results (pitfalls 1-4). M2 (weeks 2-3): Introduction, Related work, Discussion, checklist. M3 (weeks 4-6): README and code release, AI declaration, final novelty search, submit. Target: end of January 2027.
- Blockers only Pedro can clear: João's agreement and authorship; AI declaration wording; what to publish of .mem/ and CLAUDE.md; confirm C&S's subscription route.
- Biggest risk: "known result" review, as graph-does-not-help and seed-variance findings now exist nearby. Cheap test: read in full Filardo, Maganti, Venturi 2023, ST-GAT and Galli (about a day) before writing Related work. Pivot only if one shows host context explaining endpoint-GNN gains in NIDS.
- Other risks: one-GNN robustness evidence → state it (E030); negative framing → checklist and code; ToN false-positive drift unexplained → state as open.
- Building on: E-GraphSAGE, Venturi 2023/24, GIANT, Galli, R+R, Zhao & Hassan, Berhili, Arp.

### RECOMMENDED AVENUE #5 (A044): do GNN-NIDS defences survive training-seed variance?
- Feasibility: GREEN after submission. Differs from A019 (parked): A019 was one baseline at equal clean F1; this asks for the distribution of robustness over seeds and across attack channels.
- RQ: does adversarial training give E-GraphSAGE robustness that is stable across seeds and transfers from structural to feature attacks?
- Why here: 15 trained seeds, both attacks, masking check and protocol already exist. Galli et al. (NCA 2025): no repeated training runs reported, attacker cannot change features, no tabular baselines. Full text only partly read: verify.
- Claims sought: whether structural adversarial training (a) lowers the seed spread, (b) holds under shaping, (c) costs clean PR-AUC.
- Kill experiment first: as in the digest, 5 seeds, ~10 GPU-h (estimate).
- M1 (weeks 1-4): reproduce the augmentation, run the kill. M2 (weeks 5-12): 15 seeds, ToN, shaping-aware training. M3: write.
- Venues: Computers & Security, Computer Networks, IEEE TNSM; or a short conference paper.
- Main risk: adversarial training works and is stable → still a paper, as a recommendation.

## 8. What to avoid (for now)
- Any experiment before submission, except one that a reading in M1 makes necessary.
- AVENUE #2 as scoped; rescuing C5 on E-ResGAT.
- Saying "first" about seed variance or about graphs not helping.

## 9. Revision log
- 2026-10-29 · rev 1 · first saved plan; D22 reframe; closers E023, E024, E022 CIs, A035.
- 2026-12-11 · rev 2 · all closers done (E023-E035): C3 narrowed, C4 per detector, C5 scoped to E-GraphSAGE. Verdict: write now. AVENUE #2 demoted by the headroom analysis; AVENUE #5 (A044) and #6 (A045) added; four works added to the novelty check.

## References added
Rev 1: D'Amour (JMLR 2022, https://www.jmlr.org/beta/papers/v23/20-1335.html) · Ennadir (NeurIPS 2024, https://proceedings.neurips.cc/paper_files/paper/2024/hash/2a6fc6774932e7835349089b0287ed2c-Abstract.html) · Le & Cao (https://arxiv.org/abs/2601.13303) · Zhao & Hassan (https://arxiv.org/abs/2609.12263) · Mouzaoui (SECRYPT 2026, https://mouzaouimatthieu.github.io/files/SECRYPT2026-slides.pdf) · Galli (NCA 2025, https://arxiv.org/abs/2608.24454) · Berhili (C&S 2026, https://www.sciencedirect.com/science/article/abs/pii/S0167404826003949) · Ngo (https://arxiv.org/abs/2605.05534) · Apruzzese (EuroS&P 2023, https://arxiv.org/abs/2305.00550)
Rev 2: Filardo (https://arxiv.org/abs/2606.24219) · Maganti (https://arxiv.org/abs/2604.19514) · Venturi et al., Practical Evaluation of GNNs in NIDS (https://ceur-ws.org/Vol-3488/paper29.pdf; skimmed only) · Parkar et al., ST-GAT (https://arxiv.org/abs/2611.19109)
