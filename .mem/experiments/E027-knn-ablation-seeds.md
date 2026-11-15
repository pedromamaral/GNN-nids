# E027 k-NN graph ablation over 5 training seeds, UNSW GCN+GAT (A038)
Status: RUN + FETCHED 2026-11-12 (sha 304cf53, scripts/queue_E027.sh; GPUserver1 results/graph_ablation/E027/20261112_153548; .mem/results/E027.json, E023 per-seed files in E023.json). ANALYSED 2026-11-12: SUPPORTED. Planned 2026-11-05 (D24). Serves C1 (robustness of K04, 1 seed in E007). Runs before paper-plan. E026 is reserved for the ToN rerun (E025 card).
## Hypothesis
K04 holds over training seeds: the k-NN graph adds no detection power over no edges. For each seed, F1(knn) − F1(none) < .02 for GCN and GAT.
## Change
Run experiments/06_graph_ablation.py (knn / none / random) on the 5 E023 training seeds. Report ΔF1 per condition and the fraction of changed predictions.
Also fetch per-seed decomposition.csv and the summary CSVs from E023 (results/decomposition): exact per-seed structure effect and adaptive gain, cell count, go_no_go.csv, churn (ncr_global, ncr_malicious).
## Config
UNSW, k=5, L=1, training seeds 42-46, same checkpoints as E023 if still present. Random graph: fixed number of draws per seed, set at implementation and recorded here.
Implementation: no code change; 06 already takes multiple checkpoints. Queue runs 06 on the 10 E023 checkpoints (all present on GPUserver1, results/runs/*unsw*_{gcn,gat}_k_5_seed_4[2-6]) with `--random-seeds 0 1 2 --save-window-counts --output-dir results/graph_ablation/E027`, then rm data/graphs/*. Random graph: 3 draws per seed (0,1,2). Smoke (1 ckpt, 20 windows) OK 11-10. Disk 4.8 GB free; the k-NN test cache is rebuilt (~30 s) and removed at the end. E023 per-seed files are fetched at the fetch step (decomposition/<run>/decomposition.csv, churn).
Was to check at implementation (done): checkpoints on GPUserver1 (retrain with TRAIN_MISSING if gone), whether 06 supports k-NN checkpoints across seeds, GPU-h, disk (~4.6 GB free on GPUserver1 as of the last STATE).
Out of scope: ToN GCN 5 seeds and eps >.10; they stay 1-seed and are stated as such in the paper unless a later decision adds them.
## Success criterion (set before running)
- Supported: F1(knn) − F1(none) < .02 in 5/5 seeds for both models (.02 as in the C2 rule, project.md).
- Refuted: F1(knn) − F1(none) ≥ .02 in 5/5 seeds for either model → revise C1.
- Anything else: inconclusive, report per-seed values.
- Random-graph drops (E007: UNSW F1 .21 GCN, .15 GAT) are reported, not part of the criterion: they show dependence on a plausible neighbourhood, not a gain from the graph.
## Results (.mem/results/E027.json, E023.json; 5 training seeds 42-46, random = mean of 3 draws)
| model | F1 knn | F1 none | F1 random | knn − none (range) | changed by none: all / malicious |
|---|---|---|---|---|---|
| GCN | .9749±.0006 | .9949±.0005 | .206±.008 | −.0200±.0007 (−.0209..−.0193) | .35-.38% / 2.4-3.3% |
| GAT | .9870±.0006 | .9950±.0001 | .137±.025 | −.0080±.0006 (−.0087..−.0073) | .14-.17% / 0.7-1.3% |
Seed 42 reproduces E007 (.975/.995/.21, .986/.995/.15). Random graph changes 9-11% of predictions.
E023 per-seed (pgd, 5 attack seeds per cell, grid complete: 10 dirs × 18 cells): structure effect per seed GCN .0014-.0017 (ε.05), .0028-.0030 (ε.10), GAT ≤.0009; adaptive gain per seed ≤.0045 (max GAT ε.10 s43) → <.03 in 5/5 seeds in all 4 cells, exact (replaces the analytic ceiling .028). Malicious-neighbour churn (ncr_malicious, pgd): 11-18% at ε.05, 17-27% at ε.10; global 1.2-2.8%.
## Interpretation
- Criterion met: knn − none < .02 in 5/5 seeds for both models (it is negative in 10/10). Verdict: SUPPORTED. K04 holds over training seeds.
- Stronger than K04: dropping the edges at test time RAISES F1 in 5/5 seeds for both models (GCN +.020, GAT +.008; sd .0007, one-sided sign/Wilcoxon p=.031 each). The graph is not only redundant, it costs F1 on UNSW. Delta ≫ seed noise (.0006).
- Random graph: F1 .11-.22 → the model depends on neighbours being similar, not on the graph adding information (reported, not part of the criterion).
- Caveats: test-time ablation of a model trained WITH the graph (no retraining without edges; the same-flow MLP REF .9985 is the retrained analogue); UNSW is saturated (K02); k=5, L=1 only; ToN GCN remains 1 seed (E007), out of scope (D24); precision/recall split of the +.020 not fetched.
