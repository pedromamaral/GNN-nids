#!/usr/bin/env bash
# E030: E-ResGAT endpoint GNN on CTU-13: C2 rule (P1) + K16 replication (P2) (A034, D30). GPUserver1 or GPUserver2 (needs CTU-13 data,
# E018 tab scores, E020/E021 MLP caches: GPUserver2 has them).
# MODE=smoke: unit tests + train seed 42 + clean scores (check PR-AUC >= .5 and recall@1%FPR >= .5 before MODE=full)
# MODE=full (default): train 43-56, clean scores + 07 vs E018 (seeds 42-46), E021 attack grid on 15 seeds, strength check on seed 42.
# Graph-cache cleanup (data/graphs/*) after the batch is left to Pedro (harness rule; see STATE 'Open for Pedro').
set -u
cd ~/GNN-nids
MODE=${MODE:-full}
run() { GPU=${GPU:-0} TQDM_DISABLE=1 scripts/container.sh run "$1"; }
ckpt() { ls -d results/runs/*_ctu13_eresgat_endpoint_ip_w10000_cwbal_L2_seed_$1/best_checkpoint.pt 2>/dev/null | head -n 1; }
train() { run "python experiments/01_baseline_training.py --dataset ctu13 --graph endpoint --model eresgat --node-key ip --window-size 10000 --epochs 50 --class-weight balanced --seed $1 --deterministic"; }
COMMON="--ctu13-dir data/raw/ctu13/CTU-13-Dataset"
if [ "$MODE" = smoke ]; then
  run "python -m pytest -q tests/test_endpoint_graph.py"
  train 42
  run "python experiments/06_graph_ablation.py --checkpoints $(ckpt 42) --save-scores --scores-only --output-dir results/E030/smoke"
  echo E030_SMOKE_DONE; exit 0
fi
for s in $(seq 42 56); do [ -z "$(ckpt $s)" ] && train $s; done
CK=$(for s in 42 43 44 45 46; do ckpt $s; done | tr '\n' ' ')
run "python experiments/06_graph_ablation.py --checkpoints $CK --save-scores --scores-only --output-dir results/E030_gnn_ip"
G=$(ls results/E030_gnn_ip/*/scores.npz | head -n 1)
P=$(ls results/E018_tab_plain/*/scores.npz | head -n 1); H=$(ls results/E018_tab_hostip/*/scores.npz | head -n 1)
run "python experiments/07_threshold_free.py --gnn eresgat_ip=$G --tab plain_cw=$P --tab hostip_cw=$H --target eresgat_ip --pairs eresgat_ip,hostip_cw:xgboost eresgat_ip,hostip_cw:mlp eresgat_ip,plain_cw:xgboost eresgat_ip,plain_cw:mlp --out results/E030_threshold_free.json"
for s in $(seq 42 56); do
  if [ "$s" -le 46 ]; then MC="--model-cache results/E020_models/seed_$s"; else MC="--model-cache results/E021_models/seed_$s"; fi
  run "python experiments/08_context_decomposition.py --seed $s $COMMON $MC --gnn-checkpoint $(ckpt $s) --no-xgb --attack-seeds 0 1 --betas 0.1 0.5 --rhos 0 0.5 1 --delay-modes off --output-dir results/E030/seed_$s"
done
MC="--model-cache results/E020_models/seed_42"
run "python experiments/08_context_decomposition.py --seed 42 $COMMON $MC --gnn-checkpoint $(ckpt 42) --no-xgb --attack-seeds 0 --betas 0.5 --rhos 0 0.5 1 --no-superadd --delay-modes off --steps 100 --output-dir results/E030/strength_steps100"
run "python experiments/08_context_decomposition.py --seed 42 $COMMON $MC --gnn-checkpoint $(ckpt 42) --no-xgb --attack-seeds 0 --betas 0.5 --rhos 0 0.5 1 --no-superadd --delay-modes off --restarts 3 --output-dir results/E030/strength_restarts3"
echo E030_DONE
