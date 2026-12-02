#!/usr/bin/env bash
# E033: k-NN decomposition at eps .15/.25 (A041, D32, C1b/K05). UNSW GCN+GAT, the 10 E023 ckpts (seeds 42-46, k=5, L=1), attack seeds 42 43.
# Config-only: scripts/run_phase1.sh (TRAIN_MISSING=0: aborts per ckpt if missing) → 05 per ckpt → 05b report.
# Output outside results/decomposition so E023's 05b report (rglob) never mixes the two grids.
# MODE=smoke: GCN seed 42, attack seed 42, eps .25, 20 test windows. MODE=full (default).
# Graph-cache cleanup (data/graphs/*) left to Pedro (harness rule).
set -u
cd ~/GNN-nids
MODE=${MODE:-full}
n=$(ls -d results/runs/*_nf-unsw-nb15-v3_{gcn,gat}_k_5_seed_4[2-6] 2>/dev/null | wc -l)
[ "$n" -ge 10 ] || { echo "E033_ABORT_MISSING: $n/10 E023 ckpts"; exit 1; }
f=$(df -BG --output=avail . | tail -n 1 | tr -dc 0-9); [ "$f" -ge 2 ] || { echo "E033_ABORT_DISK (${f}G free)"; exit 1; }
if [ "$MODE" = smoke ]; then
  OUT=results/E033_decomposition_smoke
  GPU=${GPU:-0} TQDM_DISABLE=1 TRAIN_MISSING=0 DATASETS="nf-unsw-nb15-v3" MODELS="gcn" TRAINING_SEEDS="42" ATTACK_SEEDS="42" \
    EPSILONS="0.25" EXTRA_ARGS="--output-dir $OUT --max-windows 20" REPORT_DIR=$OUT scripts/container.sh phase1
  echo E033_SMOKE_DONE; exit 0
fi
OUT=results/E033_decomposition
GPU=${GPU:-0} TQDM_DISABLE=1 TRAIN_MISSING=0 DATASETS="nf-unsw-nb15-v3" MODELS="gcn gat" TRAINING_SEEDS="42 43 44 45 46" ATTACK_SEEDS="42 43" \
  EPSILONS="0.15 0.25" EXTRA_ARGS="--output-dir $OUT" REPORT_DIR=$OUT scripts/container.sh phase1
echo E033_DONE
