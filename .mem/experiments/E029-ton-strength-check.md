# E029 ToN PGD strength check for Part 3 (A039, D27)
Status: ANALYSED 2026-12-01 (sha 00bb9de; ran GPUserver1 11-15 22:08 → 11-16 00:02 server clock, ~2 GPU-h; .mem/results/E029.json). Serves C4, K15/K19. Mirrors E020's strength check (CTU-13) on ToN.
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
Smoke (GPUserver1, s45, restarts 3, steps 3, rho 0): attack + eval ran; summarize() KeyError 1.0 only because smoke used rho 0 alone (summary needs rho 0 and 1); full run uses rho 0 .5 1.
## Results (vs E026 attack seed 0, same training seeds; β .5; white-box GNN/MLP, transfer XGB)
| det | seed | Δ_A E026/100st/3rst | Δ_B E026/100st/3rst | G E026/100st/3rst |
|---|---|---|---|---|
| GNN ip | 43 | .0389/.0388/.0391 | .0978/.0990/.0979 | 0/0/0 |
| GNN ip | 45 | .0938/.0943/.0941 | .0599/.0603/.0601 | 0/0/0 |
| GNN ip | 46 | .0085/.0095/.0093 | .1757/.1762/.1760 | 0/.0019/0 |
| MLP host-ip | 43 | .0335/.0325/.0335 | .0645/.0655/.0645 | .0272/.0255/.0285 |
| MLP host-ip | 45 | .1447/.1410/.1459 | .2718/.2730/.2718 | .1134/.1126/.1139 |
| MLP host-ip | 46 | .1033/.1040/.1040 | .1669/.1679/.1669 | 0/0/0 |
- Thresholds identical in all 9 seed×variant cells; clean recall identical for MLP/XGB, GNN differs by ≤ .0003 (nondeterministic GNN inference, fixed model and threshold).
- Max |change| vs E026 over all detectors × {Δ_A, Δ_B, Δ_C*, G, S_signed}: .0086 (XGB plain transfer s45 Δ_A at 100 steps; XGB host-ip s45 .0081); white-box MLP ≤ .0037, GNN ≤ .0035. ≈2× the CTU-13 E020 bound (.004). More steps do not raise Δ uniformly (MLP s45 Δ_A .1447 → .1410 at 100 steps).
## Interpretation and verdict (analysis-reviewer used; 3 wording fixes adopted)
- Evaluable: SUPPORTED, near-identical (GNN clean recall ≤ .0003 jitter from nondeterministic inference; not attack noise).
- Converged (every Δ ≤ .01): SUPPORTED, max .0086 (nominal margin; ToN bound ≈2× CTU-13).
- MLP joint gain real (G s45 ≥ .03 both variants): SUPPORTED, .1126/.1139 → K19(b) stands; s43 stays just below .03 (.026-.029). E029 only removes the optimisation-artefact objection; the per-detector C4 claim rests on E026 (n=5, G ≥ .03 in 1/5 MLP seeds).
- GNN Δ_A not under-optimised (no rise > .03): SUPPORTED, max rise +.001 → K19(c, d) hold. GNN s46 Δ_A moved .001 between variants: attack noise on ToN is ≈.001, not .0004.
- Scope: 3/5 training seeds (42, 44 unchecked) × 1 attack seed. Δ_A remains a lower bound (L1 frozen pkt-size/IAT).
