# Eval cases (analyze verdicts; append-only)
format: E### Hx | agent | pedro | corrected | must notice | date

E029 H1-evaluable | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: thresholds identical; GNN clean-recall jitter ≤ .0003 is nondeterministic inference, not attack noise (reviewer fix) | 2026-12-01
E029 H2-converged | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: max Δ change .0086 ≤ .01 but ≈2× CTU-13 bound; largest shifts on XGB transfer, white-box ≤ .0037 | 2026-12-01
E029 H3-MLP-G-real | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: s45 G .113 in both variants ≥ .03; E029 only removes the artefact objection, per-detector C4 still rests on E026 1/5 seeds | 2026-12-01
E029 H4-GNN-dA | agent: SUPPORTED | pedro: SUPPORTED | corrected: no | must notice: max Δ_A rise +.001 ≪ .03; only 3/5 training seeds × 1 attack seed checked | 2026-12-01
