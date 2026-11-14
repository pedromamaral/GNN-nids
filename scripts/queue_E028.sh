#!/usr/bin/env bash
# E028: host-disjoint check (A035, replaces the infeasible filter on E022). GPUserver2 (CTU-13 raw data). CPU only, saved scores:
# GNN ip/isolated from E016, class-weighted tabular plain/host-ip from E018 (same flows as 07 verified), default split (train 1-8, test 9/10/13).
cd ~/GNN-nids
G=""; for k in ip isolated; do f=$(ls results/E016_gnn_${k}/*/scores.npz | head -n 1); G="$G --gnn $k=$f"; done
P=$(ls results/E018_tab_plain/*/scores.npz | head -n 1); H=$(ls results/E018_tab_hostip/*/scores.npz | head -n 1)
GPU=0 TQDM_DISABLE=1 scripts/container.sh run "python experiments/09_host_disjoint.py $G --tab plain_cw=$P --tab hostip_cw=$H --out results/E028.json"
echo E028_DONE
