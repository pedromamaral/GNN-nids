#!/usr/bin/env bash
# E031: seed-ensemble (mean logit) attack, CTU-13 (A036, D30). GPUserver2 (CTU-13 data, E014/E021 ckpts).
# 3 disjoint 5-member ensembles of E-GraphSAGE ip cwbal (E014: 42-46, E021: 47-56), white-box on the ensemble,
# members scored as transfer targets. E021 grid (beta .1/.5, rho 0/.5/1 + budget-matched A/B, delay off, attack seeds 0 1).
# MODE=check (ckpt pre-check only) | smoke | full (default). Scaler from the E020 seed-42 MLP cache (tab family skipped).
# Graph-cache cleanup (data/graphs/*) after the batch is left to Pedro (harness rule; see STATE 'Open for Pedro').
set -u
cd ~/GNN-nids
MODE=${MODE:-full}
run() { GPU=${GPU:-0} TQDM_DISABLE=1 scripts/container.sh run "$1"; }
ckpt() { ls -d results/runs/*_ctu13_egraphsage_endpoint_ip_w10000_cwbal_L2_seed_$1/best_checkpoint.pt 2>/dev/null | head -n 1; }
missing=0
for s in $(seq 42 56); do
  c=$(ckpt $s); if [ -z "$c" ]; then echo "MISSING ckpt seed $s"; missing=1; else echo "ok seed $s: $c"; fi
done
[ -d results/E020_models/seed_42 ] || { echo "MISSING results/E020_models/seed_42 (scaler)"; missing=1; }
if [ "$missing" = 1 ]; then echo E031_ABORT_MISSING; exit 1; fi
[ "$MODE" = check ] && { echo E031_CHECK_OK; exit 0; }
ens() { local out=""; for s in $(seq $1 $(($1 + 4))); do out="$out $(ckpt $s)"; done; echo $out; }
COMMON="--ctu13-dir data/raw/ctu13/CTU-13-Dataset --seed 42 --model-cache results/E020_models/seed_42 --families gnn --delay-modes off"
if [ "$MODE" = smoke ]; then
  run "python -m pytest -q tests/test_context_attack.py"
  run "python experiments/08_context_decomposition.py $COMMON --ensemble-checkpoints $(ens 42) --attack-seeds 0 --betas 0.5 --rhos 0 1 --no-superadd --steps 3 --max-chunks 1 --output-dir results/E031/smoke"
  echo E031_SMOKE_DONE; exit 0
fi
for e in 42 47 52; do
  run "python experiments/08_context_decomposition.py $COMMON --ensemble-checkpoints $(ens $e) --attack-seeds 0 1 --betas 0.1 0.5 --rhos 0 0.5 1 --output-dir results/E031/ens_$e"
done
# strength check on ensemble 42-46 (E029 style)
run "python experiments/08_context_decomposition.py $COMMON --ensemble-checkpoints $(ens 42) --attack-seeds 0 --betas 0.5 --rhos 0 0.5 1 --no-superadd --steps 100 --output-dir results/E031/strength_steps100"
run "python experiments/08_context_decomposition.py $COMMON --ensemble-checkpoints $(ens 42) --attack-seeds 0 --betas 0.5 --rhos 0 0.5 1 --no-superadd --restarts 3 --output-dir results/E031/strength_restarts3"
echo E031_DONE
