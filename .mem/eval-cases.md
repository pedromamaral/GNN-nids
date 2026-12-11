# Eval cases (analyze verdicts; append-only)
format: E### Hx | agent | pedro | corrected | must notice | date

E029 H1-evaluable | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: thresholds identical; GNN clean-recall jitter ≤ .0003 is nondeterministic inference, not attack noise (reviewer fix) | 2026-12-01
E029 H2-converged | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: max Δ change .0086 ≤ .01 but ≈2× CTU-13 bound; largest shifts on XGB transfer, white-box ≤ .0037 | 2026-12-01
E029 H3-MLP-G-real | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: s45 G .113 in both variants ≥ .03; E029 only removes the artefact objection, per-detector C4 still rests on E026 1/5 seeds | 2026-12-01
E029 H4-GNN-dA | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: max Δ_A rise +.001 ≪ .03; only 3/5 training seeds × 1 attack seed checked | 2026-12-01
E031 P1 | agent: MIXED | pedro: MIXED | corrected: no | must notice: 1/3 ensembles above the single-seed median → neither pre-registered branch fires; no mean effect (.372 vs .388, sd .18); reviewer proposed INCONCLUSIVE, Pedro accepted MIXED | 2026-12-02
E031 P2 | agent: NOT MET (indicative) | pedro: NOT MET | corrected: no | must notice: sd of 3 values (.133) has a CI ≈ [.07,.84] → "not met", not "refuted" | 2026-12-02
E031 K16-flag | agent: FLAG (masking) | pedro: FLAG accepted → K16 revised | corrected: no | must notice: ensemble-crafted transfer beats the member's own white-box PGD on the 'robust' seeds 42/49/55 at the same operating point → robust seeds are partly masked; ×30 → ×11, 3/15 → 1/15 | 2026-12-02
E030 P1 | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: E-ResGAT is weaker and less stable than E-GraphSAGE (PR-AUC .820 vs .855), so it is only a weak extra test of C2 | 2026-12-10
E030 P2 | agent: INCONCLUSIVE | pedro: INCONCLUSIVE | corrected: no | must notice: the registered Δ_A (D31 max with ensemble transfer) was never run; white-box variance is confounded by clean recall .17-.98 | 2026-12-10
E032 P1 | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: random graph does not collapse F1 on ToN, so K04's near-copy mechanism is UNSW-only (reviewer) | 2026-12-10
E033 P1 | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: 05b "no-go" means the structure-matters test failed, i.e. it supports P1 | 2026-12-10
E034 P1 | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: bound is one-sided (tests 'graph does not help'), so do not write 'mild' or claim oversmoothing as the cause | 2026-12-10
E035 P1 | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: reference is the class-weighted MLP (.930), not the unweighted .953; 'no depth effect' and 'one-hop GNN = host context learned worse' are not supported (reviewer) | 2026-12-10
E030 P2 | agent: MIXED | pedro: MIXED | corrected: no | must notice: loss is bounded by clean recall, so unstable recall (.17-.98) inflates both the CV and the Spearman; first draft wrongly said 'seed dependence replicates' (reviewer) | 2026-12-11
