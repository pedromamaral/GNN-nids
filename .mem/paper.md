# Paper plan (Computers & Security; refreshed 2026-12-02). Framing D22, C4 wording D28. Writing: research-paper-writer skill with paper.md + project.md + conclusions.md + strategy.md + paper/figs outputs.
# Figure/table scripts: paper/figs/<id>_*.py, read .mem/results/*.json only, write paper/figs/out/. F1-F5 and T1-T6 exist (12-10; tables in paper/figs/out/t*.tex, booktabs, two-column Elsevier). Run: each paper/figs/[ft]*.py (requirements.txt: matplotlib). PDFs are saved without metadata (figlib.save).

## Claim → evidence → figure/table → status
| claim | evidence | fig/table (script) | experiments (json) | status |
|---|---|---|---|---|
| protocol | K01 TTL artefact; D03/D04/D06 | T1 datasets, splits, attack %, dropped features, TTL evidence (t1_protocol.py) | E001, E002, E011 | ready |
| baselines | REF lines | T2 test F1 / ROC-AUC / PR-AUC: XGB, MLP, k-NN GCN/GAT, E-GraphSAGE ip/ipport/isolated, host/window ctx × UNSW/ToN/CTU-13 (t2_baselines.py) | E002, E005, E008, E011, E013, E014, E016, E019 | table ready (t2); 1-seed cells marked (k-NN ToN E005, UNSW endpoint E008); UNSW saturated (K02) |
| C1a k-NN graph redundant | K04 (5 seeds UNSW, ToN 1 seed) | F1 knn/none/random bars, GCN+GAT (f1_knn_ablation.py) | E027, E032, E034 | fig ready (f1) |
| C1b rewiring inconsequential | K05 (5×5, ε ≤.10) | F2 feature vs structure effect vs adaptive gain + churn, per seed (f2_knn_decomp.py) | E023, E033 (ε .15/.25, 5×2); churn in text only | fig ready (f2) |
| C2 endpoint gain = host context | K11 (ToN), K14 (CTU-13), 5 seeds, block-bootstrap CIs | F3 PR-AUC per detector × dataset with seed dots + CI of gap (f3_prauc_gap.py); shuffle ablation in text (K07, K13) | E018 (CTU-13, class-weighted), E019 (ToN), E030, E035 | fig ready (f3) |
| C3 context transfers, GNN does not | K17 (family-disjoint E022; host-disjoint MLP E028) | T3 unseen families + unseen hosts PR-AUC gaps with CIs (t3_transfer.py) | E022, E028 | table ready (t3); XGB family-disjoint only (D27, limitation) |
| C4 separate eval suffices for the GNN, per detector | K15 (CTU-13, 15 seeds), K19 (ToN 5 seeds, PGD checked E029), D28 | F4 Δ recall vs budget β: A / B / joint vs best single, 4 detectors × 2 datasets (f4_joint_budget.py); T4 G and S per detector, seeds with G ≥ .03 (t4_gain.py) | E020, E021, E026, E029 (E017 pilot not plotted) | f4 ready (joint = best split over ρ incl. 0 and 1, so joint ≥ best single by construction: caption must say), t4 ready; MLP ToN exception n=1/5 → caveat, not headline |
| C5' seed-dependent robustness (K16) | K16 (CTU-13 15 seeds), K19c (ToN replicates in ratio) | F5 Δ_A per training seed GNN vs MLP, paired, GNN as white-box AND max(white-box, ensemble-transfer) (D31) (f5_seed_lottery.py); T5 Spearman of clean predictors on both (t5_predictors.py); ensemble rows (E031) as 'no reliable mitigation' | E021, E026, E031 | f5 ready, t5 ready; headline ×11 / CV .39 / 1/15 robust as lower bounds (D31); 2nd architecture E030 pending |
| X operating points under drift | K10, K11 (F1@.5 fragile), K14 (val thresholds), K18 (ToN 1% FPR not evaluable) | T6 realised test FPR of val thresholds + recall@1/5% FPR per detector (t6_operating_point.py) | E016, E019, E020, E025 | table ready (t6); benign-tail cause undiagnosed (state as open) |
| C5 construction as defence | - | - | - | out of scope (A013 = Avenue #2) |

Kill rules (strategy-plan digest), checked 12-02: Kill 1 → GNN ToN CV(Δ_A β.5) ≈ 1.3 > .3 keeps "seed-dependent"; G ≥ .03 0/5 GNN, 1/5 MLP (s43 .028 < .03) → C4 per detector by D28 anyway. Kill 2 → MLP unseen-host gain +.199 ≥ .10 (XGB uninformative, D27). Kill 3 → not fired (E023).

## Outline (section → claims → figs)
1. Introduction: GNN-NIDS claims vs protocol; 4 pitfalls + operating-point note; contributions → all C.
2. Background and related work: E-GraphSAGE, k-NN flow graphs (#10), adversarial GNN-NIDS (Venturi 2024/25, GIANT, Mouzaoui), evaluation critiques (Arp, R+R, Zhao & Hassan, Berhili), underspecification (D'Amour, Ennadir, Le & Cao).
3. Evaluation protocol: datasets, chronological 60/20/20 (CTU-13 by scenario + unseen-family split), 44 features, identity hidden, controls (isolated, host ctx, window ctx), metrics (PR-AUC, block bootstrap, recall@FPR), 5 seeds → T1, T2.
4. Pitfall 1, the k-NN graph adds nothing → C1 → F1, F2.
5. Pitfall 2, host context posing as topology → C2, C3 → F3, T3.
6. Pitfall 3, attacking features and structure separately → C4: threat model, byte budget, A/B/C, G and S → F4, T4.
7. Pitfall 4, robustness from one training seed → K16 → F5, T5.
8. Operating points under temporal drift → X → T6.
9. Discussion: checklist for GNN-NIDS evaluation; limitations (UNSW saturated, C1 ToN 1 seed, ε >.10 1 seed, XGB family-disjoint only, MLP exception 1/5, one GNN architecture, L1 frozen pkt-size/IAT → Δ_A lower bound, 5% vs 1% FPR not comparable, benign tail undiagnosed).
10. Conclusion.

## Optional, before submission only if Pedro wants the stretch venue
A034 2nd endpoint GNN (C2 + K16 generality, ~8 GPU-h) · A036 seed ensemble as mitigation for K16 (turns finding into a recommendation). Neither is needed for C&S (strategist rev 1).
