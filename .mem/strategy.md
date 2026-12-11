# Strategy (digest of docs/LITERATURE_REVIEW.md, 2026-10-12; revised 2026-10-29 after D22)
lit-graph: docs/lit-graph/gnn-nids (in repo)

Lit graph: docs/lit-graph/gnn-nids/ (in repo: kg_nodes/edges.jsonl, gap_matrix.json, citation_graph.graphml). Shared lit-graph root: ~/Library/CloudStorage/OneDrive-FCTNOVA/Docencia/Research/lit-graph/ (gnn-nids copied there 2026-10-14; repo copy is the working copy). Strategy plan: docs/lit-graph/gnn-nids/strategy-plan.md (rev 1, 2026-10-29; digest at top). Verdict: PUBLISHABLE in C&S after closers E023, E024, E022 CIs, A035.

## Venue
Computers & Security (main). Stretch: IEEE TIFS/TDSC. Conference route: ACSAC, RAID. Fallback for Avenue #2: Computer Networks / IEEE TNSM.

## Novelty claim (D22 reframe)
Evaluation-methodology paper on GNN-NIDS. Same chronological split, identity hidden, tabular host-context controls, multi-seed and threshold-free metrics show:
(1) feature-derived k-NN graphs are redundant: no structural gain, and attack-induced rewiring has no effect (G1);
(2) endpoint-GNN gains are host context, not topology. Tabular host context beats them and transfers to unseen botnet families, the GNN does not (G5; it does transfer to unseen hosts, D35);
(3) the first equal-budget A/B/C decomposition with a joint shaping+decoy attacker finds separate evaluation suffices: joint ≈ best single attack, subadditive on host context (G2, G3);
(4) GNN shaping robustness varies ×11 across training seeds (D31) and no clean/val metric we tested reliably predicts it, so single-seed robustness claims are unreliable (G6).

## Gaps
- G1 k-NN redundancy has no mechanism or attack analysis (only #10 preprint claims redundancy).
- G2 No feature/structure/interaction decomposition anywhere.
- G3 No own-flow-shaping + injection attacker (GIANT = injection only).
- G4 Construction-as-defence untested in NIDS (parked, A013).
- G5 No chronological + same-split XGBoost comparison for endpoint GNNs.
- G6 (2026-10-29) GNN-NIDS robustness papers report 1 training seed. Seed variance of adversarial robustness was thought unmeasured in NIDS; 2026-12-10: no longer safe, arXiv 2606.24219 (non-graph NIDS) reports multi-seed robustness → see paper-text.md. **Novelty threat:** underspecification (D'Amour et al., JMLR 2022) shows the general phenomenon. Our contribution is the NIDS/GNN instance + the contrast with tabular (CV .46 vs .10) + val-unpredictability. Must cite and position. Verify in the strategist revision.

## Closest work (threats to novelty)
- #10 "From Flow Features to Communication Topology" (Preprints.org 2026): CICIoMT2024, window level, RF baseline; k-NN redundancy claim, no mechanism, no attacks.
- GIANT (WWW 2026, doi 10.1145/3774904.3792601): joint injection (endpoints + features of injected flows), injection-only, random 80/20 split, no tabular baselines, no k-NN graphs.
- Venturi et al. 2024 (arXiv 2403.11830): feature and structural attacks evaluated separately; GNN robust to features, one injected flow collapses E-GraphSAGE. Venturi 2025 (NCA): adversarial-training defence.
- R+R ACSAC 2025 (doi 10.1109/acsac67867.2025.00050) and, separately, Zhao & Hassan arXiv 2609.12263 (CCS '26 format, 'First-Principles Evaluation of GIDS'): critiques of unsupervised temporal GIDS; encoder-free PCA control ranks first on 2/4 datasets; 2 crafted edges evade; no host-context control, attacks single-run. (Earlier versions of this file conflated the two.)
- Mouzaoui et al. SECRYPT 2026: flow-injection only, X-IIoTID; combined feature+structure listed as future work (supports G3). Galli/Venturi et al. NCA 2025 (arXiv 2608.24454): adversarial training of E-GraphSAGE on CTU-13 + ToN.
- Berhili et al., Computers & Security 2026: evaluation-protocol inflation, tabular only → venue precedent for a protocol paper. Closest in spirit to the D22 framing (methodology critique) → differentiate: supervised flow-level GNNs, adversarial decomposition, seed variance.
- Arp et al., Dos and Don'ts of ML in Computer Security (USENIX Sec 2022, doi 10.48550/arxiv.2010.09470): pitfall taxonomy. Our findings instantiate it for GNN-NIDS.
- E-GraphSAGE (Lo et al., NOMS 2022): random 70/30, reported baselines, source IPs remapped. Pujol-Perich 2022: accuracy similar to MLP/RF, robust to size/IAT shifts.
- Checked 2026-10-29 (strategist rev 1): C5/G6 phenomenon is known — D'Amour et al. JMLR 2022; Ennadir et al. NeurIPS 2024 (init scheme changes GNN robustness at similar clean acc); Le & Cao arXiv 2601.13303 (seed variance of certified robustness). Claim the NIDS instance, magnitude, GNN-vs-tabular contrast and consequence, not the phenomenon. No GNN-NIDS paper found reporting robustness over training seeds or unseen-family splits with context controls.

## Publishability check (2026-10-29)
| item | status |
|---|---|
| novelty | G1-G3, G5 open; G6 novel for NIDS only (underspecification) |
| vs literature | literature numbers are random-split → not comparable; same-split controls are our point |
| effect vs noise | K11/K14/K15/K16/K17 ≫ seed noise (5-15 seeds); C1 1 seed → E023 |
| missing | E023 (C1 seeds), E024 ToN Part 3 (A033); E022 bootstrap CIs (fetch TODO); 2nd GNN parked (A034) |
| reproducibility | configs/queue scripts/shas per run; fixed protocol D03/D04/D06 |
| venue fit | good as a methodology paper (D22) |
Verdict: **iterate** (E023, E024) → paper-plan.
2026-10-29 strategist rev 1: **publishable (C&S) after closers** E023, E024, E022 bootstrap CIs, A035 host-disjoint check; stretch ACSAC/RAID needs A034 (+A036). Kill rules in strategy-plan digest.

## Strongest baselines (our protocol, results/*.json)
REF lines live in conclusions.md. Literature numbers are on random splits and not comparable (TODO: extract their F1s into REF lines if a comparison table is needed).

## Publishability check (2026-11-12)
| finding | evidence now | open |
|---|---|---|
| C1 k-NN redundant | K05 firm on UNSW (E023, 5×5, ε ≤.10); K04 ablation 1 seed | E027 running (5 seeds). ToN GCN and ε >.10 stay 1 seed (D24); UNSW is saturated (K02) → reviewer risk |
| C2 gains = host context | K11 + K14, 2 datasets, 5 seeds, PR-AUC + CIs | none |
| C3 unseen families | K17, 5 seeds | A035 host-disjoint; E022 bootstrap CIs |
| C4 separate suffices (GNN; per detector, D28) | K15 CTU-13 15 seeds; K19 ToN 5 seeds, strength-checked (E029) | MLP exception rests on 1/5 ToN seeds; D28 confirmed 12-01; D25 not confirmed by Pedro |
| seed lottery | K16, CTU-13 only, 1 architecture, 15 seeds | E026; A034 (2nd GNN) parked |
Verdict: **iterate**, unchanged from 10-29: publishable in C&S after E027, E026, A035, E022 CIs. Since 10-29: E023 closed C1's attack half; E024 did not deliver (K18) → E026 replaces it. Main risk: findings (3) and (4) rest on CTU-13 + E-GraphSAGE only until E026.

## Publishability check (2026-12-02, paper-plan)
All closers from strategist rev 1 done: E023+E027 (C1), E026+E029 (ToN Part 3, replaces E024), E022 CIs, E028 (replaces A035). Kill rules 1-3 do not flip a claim; C4 per detector (D28). Verdict: **write** (C&S). Stretch venue would need A034 (+A036).

## Strategist rev 2 (2026-12-11; plan: docs/lit-graph/gnn-nids/strategy-plan.md, copy in OneDrive lit-graph)
Verdict: **write and submit to C&S, no experiments before submission**; overrides the 10-29/11-12/12-02 checks above. Next avenue A044 (kill experiment first), A045 alternative, A013 parked (our own results leave an injection defence ≤ .017 mean recall to recover on CTU-13). New novelty threats: arXiv 2606.24219, arXiv 2604.19514, CEUR Vol-3488 paper 29 → read in full before Related work.
