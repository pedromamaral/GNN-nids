#!/usr/bin/env bash
# E032: ToN k-NN graph ablation over 5 training seeds (A040, D32, C1a/K04). GCN k=5 w1000 L1, as E005/E007 (ToN GCN s42).
# Config-only: train missing ckpts (01 --deterministic, base_config defaults), then 06 knn/none/random x3 on all 5.
# MODE=smoke: train seed 43 only + 06 on it (check F1(knn) within .05 of E005 s42 .812). MODE=full (default): seeds 42-46.
# Reuses an existing seed-42 ckpt (E005, GPUserver2 only). Graph-cache cleanup (data/graphs/*) left to Pedro (harness rule).
set -u
cd ~/GNN-nids
MODE=${MODE:-full}
DS=nf-ton-iot-v3
run() { GPU=${GPU:-0} TQDM_DISABLE=1 scripts/container.sh run "$1"; }
ckpt() { ls -1d results/runs/*_${DS}_gcn_k_5_seed_$1 2>/dev/null | sort | tail -n 1 | sed 's|$|/best_checkpoint.pt|'; }
diskok() { local f; f=$(df -BG --output=avail . | tail -n 1 | tr -dc 0-9); [ "$f" -ge 2 ] || { echo "E032_ABORT_DISK (${f}G free)"; exit 1; }; }
SEEDS="42 43 44 45 46"; OUT=results/graph_ablation/E032
[ "$MODE" = smoke ] && { SEEDS=43; OUT=results/graph_ablation/E032_smoke; }
for s in $SEEDS; do
  diskok
  c=$(ckpt $s); [ -n "$c" ] && [ -f "$c" ] && { echo "reuse seed $s: $c"; continue; }
  run "python experiments/01_baseline_training.py --dataset $DS --model gcn --k 5 --hidden-layers 1 --seed $s --deterministic"
done
CK=""; for s in $SEEDS; do c=$(ckpt $s); [ -f "$c" ] || { echo "E032_FAILED: no ckpt seed $s"; exit 1; }; CK="$CK $c"; done
diskok
run "python experiments/06_graph_ablation.py --checkpoints $CK --random-seeds 0 1 2 --save-window-counts --output-dir $OUT"
[ "$MODE" = smoke ] && { echo E032_SMOKE_DONE; exit 0; }
echo E032_DONE
