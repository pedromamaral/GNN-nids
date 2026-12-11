#!/usr/bin/env bash
# E036: E-GraphSAGE + the flow's own features in the classifier (A046, D37, C2). CTU-13 ip cwbal, L=2, seeds 42-46 (E014 settings otherwise),
# 06 scores, 07 vs E018 class-weighted tabular and vs E016 E-GraphSAGE ip/isolated. GPUserver2 only (CTU-13 + E016/E018 scores).
# MODE=smoke: unit tests + seed 42 + clean scores (PR-AUC >= .5 before MODE=full). MODE=full (default) trains the missing seeds.
# Graph-cache cleanup (data/graphs/*) left to Pedro (harness rule).
set -u
cd ~/GNN-nids
MODE=${MODE:-full}
run() { GPU=${GPU:-0} TQDM_DISABLE=1 scripts/container.sh run "$1"; }
ckpt() { d=$(ls -td results/runs/*_ctu13_egraphsage_skip_endpoint_ip_w10000_cwbal_L2_seed_$1 2>/dev/null | head -n 1); [ -n "$d" ] && [ -f "$d/best_checkpoint.pt" ] && echo "$d/best_checkpoint.pt"; }
train() { run "python experiments/01_baseline_training.py --dataset ctu13 --graph endpoint --model egraphsage_skip --node-key ip --window-size 10000 --epochs 50 --class-weight balanced --seed $1 --deterministic"; }
f=$(df -BG --output=avail . | tail -n 1 | tr -dc 0-9); [ "$f" -ge 2 ] || { echo "E036_ABORT_DISK (${f}G free)"; exit 1; }
if [ "$MODE" = smoke ]; then
  run "python -m pytest -q tests/test_endpoint_graph.py" || { echo E036_SMOKE_FAILED_TESTS; exit 1; }
  [ -z "$(ckpt 42)" ] && train 42
  [ -n "$(ckpt 42)" ] || { echo E036_SMOKE_FAILED_TRAIN; exit 1; }
  run "python experiments/06_graph_ablation.py --checkpoints $(ckpt 42) --save-scores --scores-only --output-dir results/E036/smoke" || { echo E036_SMOKE_FAILED_SCORES; exit 1; }
  run "python -c \"import numpy as np, importlib.util as u, glob; s=u.spec_from_file_location('t','experiments/07_threshold_free.py'); t=u.module_from_spec(s); s.loader.exec_module(t); d=t.load_gnn('skip', sorted(glob.glob('results/E036/smoke/*/scores.npz'))[-1])[('skip',42)]['test']; y,p=d['y'],d['score']; thr=np.quantile(p[y==0],.99); print('E036_SMOKE pr_auc', t.average_precision(y,p), 'recall_1pct_fpr', float((p[y==1]>thr).mean()))\""
  echo E036_SMOKE_DONE; exit 0
fi
P=$(ls results/E018_tab_plain/*/scores.npz | head -n 1); H=$(ls results/E018_tab_hostip/*/scores.npz | head -n 1)
I=$(ls results/E016_gnn_ip/*/scores.npz | head -n 1); O=$(ls results/E016_gnn_isolated/*/scores.npz | head -n 1)
[ -n "$P" ] && [ -n "$H" ] && [ -n "$I" ] && [ -n "$O" ] || { echo "E036_ABORT_MISSING: E016/E018 scores"; exit 1; }
for s in 42 43 44 45 46; do [ -z "$(ckpt $s)" ] && train $s; done
CK=$(for s in 42 43 44 45 46; do ckpt $s; done | tr '\n' ' ')
[ "$(echo $CK | wc -w)" = 5 ] || { echo "E036_FAILED: $(echo $CK | wc -w)/5 ckpts"; exit 1; }
run "python experiments/06_graph_ablation.py --checkpoints $CK --save-scores --scores-only --output-dir results/E036_gnn_skip" || { echo E036_FAILED_SCORES; exit 1; }
S=$(ls results/E036_gnn_skip/*/scores.npz | tail -n 1)
run "python experiments/07_threshold_free.py --gnn skip=$S --gnn ip=$I --gnn isolated=$O --tab plain_cw=$P --tab hostip_cw=$H --target skip --pairs skip,hostip_cw:mlp skip,hostip_cw:xgboost skip,plain_cw:mlp skip,plain_cw:xgboost skip,ip skip,isolated --out results/E036_threshold_free.json" || { echo E036_FAILED_07; exit 1; }
echo E036_DONE
