#!/usr/bin/env bash
# E029: PGD strength check on ToN (A039, D27). E026 flags, seeds 43/45/46, attack seed 0, beta .5, rho 0/.5/1, delay off.
# Variants: --steps 100 and --steps 30 --restarts 3. Same caches/ckpts as E026 (no refit).
# SMOKE=1: one seed, 2 chunks, 3 steps, rho 0 only.
cd ~/GNN-nids
run() { GPU=${GPU:-0} TQDM_DISABLE=1 scripts/container.sh run "$1"; }
DS=nf-ton-iot-v3
ckpt() { ls -d results/runs/*_${DS}_egraphsage_endpoint_ip_w10000_L2_seed_$1/best_checkpoint.pt | head -n 1; }
base() { echo "python experiments/08_context_decomposition.py --dataset $DS --seed $1 --model-cache results/E024_models/seed_$1 --gnn-checkpoint $(ckpt $1) --attack-seeds 0 --betas 0.5 --delay-modes off --score-space logit --target-fpr 0.05"; }
if [ -n "$SMOKE" ]; then
  run "$(base 45) --rhos 0 --no-xgb --restarts 3 --steps 3 --max-chunks 2 --output-dir results/E029_smoke"
  echo E029_SMOKE_DONE; exit 0
fi
for s in 43 45 46; do
  run "$(base $s) --rhos 0 0.5 1 --steps 100 --output-dir results/E029_steps100/seed_$s"
  run "$(base $s) --rhos 0 0.5 1 --steps 30 --restarts 3 --output-dir results/E029_restarts3/seed_$s"
done
echo E029_DONE
