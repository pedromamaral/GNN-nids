#!/usr/bin/env bash
# E035: endpoint depth bracket (A043, D33, C2/K14). CTU-13 E-GraphSAGE ip cwbal, L in {1,3}, seeds 42-46 (E014 settings otherwise),
# 06 scores per depth, 07 vs E018 class-weighted tabular (plain_cw, hostip_cw). GPUserver2 only (CTU-13 + E018 scores), after E030.
# L1 run dirs carry no _L tag (01 tags only L!=1), so trained L1 ckpts are recorded in results/E035_ckpts_L1.txt instead of globbed.
# MODE=smoke: train L3 seed 42 + clean scores (check PR-AUC >= .5 and recall@1%FPR >= .5 before MODE=full). MODE=full (default).
# Graph-cache cleanup (data/graphs/*) left to Pedro (harness rule).
set -u
cd ~/GNN-nids
MODE=${MODE:-full}
run() { GPU=${GPU:-0} TQDM_DISABLE=1 scripts/container.sh run "$1"; }
PAT=results/runs/*_ctu13_egraphsage_endpoint_ip_w10000_cwbal
latest() { ls -td $PAT$1_seed_$2 2>/dev/null | head -n 1; }
ckpt() {  # $1 = L, $2 = seed
  if [ "$1" = 1 ]; then d=$(grep "_seed_$2\$" results/E035_ckpts_L1.txt 2>/dev/null | tail -n 1); else d=$(latest _L$1 $2); fi
  [ -n "$d" ] && [ -f "$d/best_checkpoint.pt" ] && echo "$d/best_checkpoint.pt"
}
train() {
  run "python experiments/01_baseline_training.py --dataset ctu13 --graph endpoint --model egraphsage --node-key ip --window-size 10000 --epochs 50 --class-weight balanced --hidden-layers $1 --seed $2 --deterministic"
  [ "$1" = 1 ] && latest "" $2 >> results/E035_ckpts_L1.txt
}
f=$(df -BG --output=avail . | tail -n 1 | tr -dc 0-9); [ "$f" -ge 2 ] || { echo "E035_ABORT_DISK (${f}G free)"; exit 1; }
if [ "$MODE" = smoke ]; then
  [ -z "$(ckpt 3 42)" ] && train 3 42
  run "python experiments/06_graph_ablation.py --checkpoints $(ckpt 3 42) --save-scores --scores-only --output-dir results/E035/smoke"
  echo E035_SMOKE_DONE; exit 0
fi
P=$(ls results/E018_tab_plain/*/scores.npz | head -n 1); H=$(ls results/E018_tab_hostip/*/scores.npz | head -n 1)
[ -n "$P" ] && [ -n "$H" ] || { echo "E035_ABORT_MISSING: E018 tabular scores"; exit 1; }
G=""
for L in 1 3; do
  for s in 42 43 44 45 46; do [ -z "$(ckpt $L $s)" ] && train $L $s; done
  CK=$(for s in 42 43 44 45 46; do ckpt $L $s; done | tr '\n' ' ')
  [ "$(echo $CK | wc -w)" = 5 ] || { echo "E035_FAILED: L$L $(echo $CK | wc -w)/5 ckpts"; exit 1; }
  run "python experiments/06_graph_ablation.py --checkpoints $CK --save-scores --scores-only --output-dir results/E035_gnn_L$L"
  G="$G --gnn L$L=$(ls results/E035_gnn_L$L/*/scores.npz | tail -n 1)"
done
run "python experiments/07_threshold_free.py $G --tab plain_cw=$P --tab hostip_cw=$H --target L3 --pairs L1,hostip_cw:xgboost L1,hostip_cw:mlp L3,hostip_cw:xgboost L3,hostip_cw:mlp L1,plain_cw:xgboost L3,plain_cw:xgboost L3,L1 --out results/E035_threshold_free.json"
echo E035_DONE
