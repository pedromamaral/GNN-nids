#!/usr/bin/env bash
# E034: k-NN depth sweep (A042, D33, C1a/K04). UNSW GCN+GAT, k=5, L in {2,3}, seeds 42-46 (E023 defaults otherwise), then 06 ablation.
# Config-only: 01 --hidden-layers L (run dirs tagged _L2/_L3, no clash with E023 L1) → 06 knn/none/random x3 on the 20 ckpts.
# MODE=smoke: train GCN L3 seed 42 + 06 on it (check clean F1(knn) >= .90 before MODE=full). MODE=full (default): reuses the smoke ckpt.
# Graph-cache cleanup (data/graphs/*) left to Pedro (harness rule). GPUserver1 only.
set -u
cd ~/GNN-nids
MODE=${MODE:-full}
run() { GPU=${GPU:-0} TQDM_DISABLE=1 scripts/container.sh run "$1"; }
ckpt() { ls -d results/runs/*_nf-unsw-nb15-v3_$1_k_5_L$2_seed_$3/best_checkpoint.pt 2>/dev/null | tail -n 1; }
train() { run "python experiments/01_baseline_training.py --dataset nf-unsw-nb15-v3 --model $1 --k 5 --hidden-layers $2 --seed $3 --deterministic"; }
f=$(df -BG --output=avail . | tail -n 1 | tr -dc 0-9); [ "$f" -ge 2 ] || { echo "E034_ABORT_DISK (${f}G free)"; exit 1; }
if [ "$MODE" = smoke ]; then
  [ -z "$(ckpt gcn 3 42)" ] && train gcn 3 42
  run "python experiments/06_graph_ablation.py --checkpoints $(ckpt gcn 3 42) --random-seeds 0 --output-dir results/graph_ablation/E034_smoke"
  echo E034_SMOKE_DONE; exit 0
fi
for m in gcn gat; do for L in 2 3; do for s in 42 43 44 45 46; do
  [ -z "$(ckpt $m $L $s)" ] && train $m $L $s
done; done; done
CK=$(for m in gcn gat; do for L in 2 3; do for s in 42 43 44 45 46; do ckpt $m $L $s; done; done; done | tr '\n' ' ')
[ "$(echo $CK | wc -w)" = 20 ] || { echo "E034_FAILED: $(echo $CK | wc -w)/20 ckpts"; exit 1; }
run "python experiments/06_graph_ablation.py --checkpoints $CK --random-seeds 0 1 2 --save-window-counts --output-dir results/graph_ablation/E034"
echo E034_DONE
