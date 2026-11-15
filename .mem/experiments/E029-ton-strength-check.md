# E029 ToN PGD strength check for Part 3 (A039, D27)
Status: PLANNED 2026-11-15. Serves C4, K15/K19. Mirrors E020's strength check (CTU-13) on ToN.
## Hypothesis
The E026 ToN results are not an optimisation artefact: with more PGD effort the MLP host-ip joint gain in s45 stays ≥ .03, and GNN-ip Δ_A stays small.
## Change
Config only, no code: 08 on ToN with the E026 flags (`--score-space logit --target-fpr 0.05`, E019 GNN-ip ckpts + results/E024_models caches), two variants: `--steps 100`, and `--steps 30 --restarts 3`.
## Config
Training seeds 43, 45, 46; attack seed 0; β .5; ρ 0/.5/1 with the budget-matched A/B runs; delay off. scripts/queue_E029.sh (copy of queue_E026.sh), outputs results/E029_steps100/seed_s and results/E029_restarts3/seed_s. ~1-2 GPU-h (unmeasured). Baseline for comparison: E026 attack seed 0, same seeds.
## Success criterion (set before running)
- Evaluable: clean recall and thresholds identical to E026 for the same seeds.
- Converged: every Δ (A, B, C at β .5) changes by ≤ .01 vs E026 in both variants (E020 on CTU-13: ≤ .004).
- MLP joint gain real: G in s45 ≥ .03 in both variants. Artefact: G < .03 in either (A or B was under-optimised) → K19(b) withdrawn, C4 stays "separate evaluation suffices".
- GNN: if Δ_A rises by > .03 in any seed, E026 Δ_A is under-optimised and K19(c, d) must be requalified.
## Results
-
