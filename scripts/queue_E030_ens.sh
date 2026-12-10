#!/usr/bin/env bash
# E030 P2, missing cells (D31): attack crafted white-box on each 5-seed E-ResGAT mean-logit ensemble (42-46 / 47-51 / 52-56),
# every member scored as transfer target 'gnn_s<seed>'. Same grid as E031. GPUserver2. Waits for queue_E035.sh to exit (shared GPU).
# Then Δ_A per seed = max(white-box from results/E030/seed_*, transfer from here).
set -u
cd ~/GNN-nids
run() { GPU=${GPU:-0} TQDM_DISABLE=1 scripts/container.sh run "$1"; }
ckpt() { ls -d results/runs/*_ctu13_eresgat_endpoint_ip_w10000_cwbal_L2_seed_$1/best_checkpoint.pt 2>/dev/null | head -n 1; }
for s in $(seq 42 56); do [ -n "$(ckpt $s)" ] || { echo "E030_ENS_ABORT_MISSING ckpt seed $s"; exit 1; }; done
[ -d results/E020_models/seed_42 ] || { echo "E030_ENS_ABORT_MISSING scaler"; exit 1; }
[ "${MODE:-full}" = check ] && { echo E030_ENS_CHECK_OK; exit 0; }
while pgrep -f "scripts/queue_E035.sh" > /dev/null; do sleep 60; done
ens() { local out=""; for s in $(seq $1 $(($1 + 4))); do out="$out $(ckpt $s)"; done; echo $out; }
COMMON="--ctu13-dir data/raw/ctu13/CTU-13-Dataset --seed 42 --model-cache results/E020_models/seed_42 --families gnn --delay-modes off"
run "python experiments/08_context_decomposition.py $COMMON --ensemble-checkpoints $(ens 42) --attack-seeds 0 --betas 0.5 --rhos 0 1 --no-superadd --steps 3 --max-chunks 1 --output-dir results/E030_ens/smoke"
ls results/E030_ens/smoke/*/summary.csv > /dev/null 2>&1 || { echo E030_ENS_SMOKE_FAILED; exit 1; }
for e in 42 47 52; do
  run "python experiments/08_context_decomposition.py $COMMON --ensemble-checkpoints $(ens $e) --attack-seeds 0 1 --betas 0.1 0.5 --rhos 0 0.5 1 --output-dir results/E030_ens/ens_$e"
  ls results/E030_ens/ens_$e/*/summary.csv > /dev/null 2>&1 || { echo "E030_ENS_FAILED ens_$e"; exit 1; }
done
echo E030_ENS_DONE
