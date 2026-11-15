# E026 ToN Part 3 rerun at 5% FPR on logits (A037, D25)
Status: RUN + FETCHED 2026-11-15 (5/5 seeds, clean recall check passed, NOT ANALYSED). Was: IMPLEMENTED 2026-11-12 (sha 76808ba; D25 confirmed by Pedro 11-12), smoke OK 11-12 (seed 42, 2 chunks, 3 steps: 5%-FPR logit thresholds and clean recall reproduce the E025 smoke on the same chunks; gnn_ip threshold identical), DEPLOYED 11-12 15:52 server clock on GPUserver1. Planned 2026-11-10. Serves C4 generality, K15/K16. Replaces the floored E024 (K18).
## Hypothesis
At a non-floored operating point, the CTU-13 findings replicate on ToN: (a) K15: joint ≈ best single attack at equal budget (G ≥ .03 in ≤1/5 training seeds); (b) K16: GNN-ip shaping effect Δ_A (β .5) varies across training seeds far more than across attack seeds.
## Change
- E024 grid unchanged (5 training seeds 42-46, attack seeds 0/1, β .1/.5, ρ 0/.5/1, delay off; E019 GNN-ip ckpts + results/E024_models caches, no refit).
- `--score-space logit`; operating point 5% FPR on TEST benign logits/margins (check whether 08 exposes the target FPR; add a flag if not, default 1% so E017-E024 stay reproducible).
## Config
Implementation: 08 gained `--target-fpr` (default 0.01, so E017-E024 unchanged); queue_E026.sh = queue_E024.sh + `--score-space logit --target-fpr 0.05`, outputs results/E026/seed_s. Output keys named `*_1pct_fpr` hold the value at the target FPR (config.json records target_fpr).
scripts/queue_E026.sh (copy of queue_E024.sh + the two flags); GPUserver1; ~6 GPU-h (unmeasured for ToN attacks beyond E024). Smoke: seed 42, 2 chunks, 3 steps.
## Success criterion
- Evaluable: clean recall at the operating point matches E025 (GNN .44-.48, MLP .48-.68); otherwise stop (bug).
- K15 replicated if G ≥ .03 in ≤1/5 seeds on GNN ip and S ≤ 0 on MLP host-ip in ≥4/5; refuted if G ≥ .03 in ≥3/5.
- K16 replicated (indicative, n=5) if the training-seed range of Δ_A (β .5) is ≥ 5× the attack-seed noise; refuted if within 2×.
## Caveats
Different operating point from CTU-13 (1% FPR): absolute deltas not comparable, clean recall caps Δ at ~.45 on GNN → also report Δ / clean recall. L1 from E024 still applies (pkt-size hist / IAT not recomputed).
## Results
Fetched: .mem/results/E026.json (GPUserver1 results/E026/seed_<s>/<ts>). Evaluable check (clean recall at 5% FPR on logits, attack seed 0 log lines): GNN ip .4787 / .4809 / .4757 / .4635 / .4368 (E025: .44-.48, ok); MLP host-ip .484/.627/.501/.682/.495; XGB host-ip .545/.701/.429/.638/.606; XGB plain .82-.824. Not analysed.
