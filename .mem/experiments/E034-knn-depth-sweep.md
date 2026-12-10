# E034 — knn-depth-sweep
- Avenue A042 · claims C1a · D33 · follows K04, E027 (L=1, 5 seeds UNSW: knn − none = −.020 GCN, F1 raised by removing edges 5/5). Host: GPUserver1.
## Hypotheses (written before runs; confirmatory, pre-registered 2026-12-02)
- P1: the k-NN graph stays redundant at depth 2 and 3: for each model (GCN, GAT) and L∈{2,3}, F1(knn) − F1(none) ≤ max(.01, seed sd of F1(knn)) in ≥4/5 training seeds. Falsified if knn − none exceeds that bound in ≥3/5 seeds for any model × depth (→ C1a restricted to 1-hop, stated in paper).
- Secondary (report, no verdict): F1(knn) vs L (oversmoothing: expected to fall with depth); prediction change rate knn→none per depth.
## Change / config
- Config only: 01 --model {gcn,gat} --k 5 --hidden-layers {2,3} --seed 42-46 --deterministic (UNSW, base_config defaults as E023), then 06 --random-seeds 0 1 2 --save-window-counts on the 20 ckpts. Run dirs carry _L2/_L3 tags (no clash with E023 L1 ckpts). Output results/graph_ablation/E034.
## Contract (the agent may act alone only inside this block)
```yaml
contract:
  budget: {gpu_h: 9, max_relaunches: 2, max_sessions: 3}
  may_do_alone: [config/queue script, smoke test, deploy on GPUserver1, status, fetch, summarize, analyze]
  must_ask: [model/reward/metric definition change, baseline change, pre-registration edit,
             new avenue or off-strategy idea, docker rm/stop, any host other than GPUserver1, deleting anything outside data/graphs/*, paper/ edits, depth L≥4]
  stop_when: [P1 decided, guardrail hit, 2 relaunches failed, budget spent, NaN/OOM twice, disk < 2 GB free]
  on_stop: write verdict + "Open for Pedro" in STATE.md; never start the next E### without a D#
```
## Success / guardrails
- Smoke: GCN L3 seed 42 trains; clean F1(knn) ≥ .90 (L1 ref .975); else flag oversmoothing/training failure and ask before full (a collapsed model makes the ablation uninformative).
## Status
IMPLEMENTED 2026-12-02 (sha 1cdaab9): scripts/queue_E034.sh, config-only (MODE=smoke: GCN L3 s42 + 06 → results/graph_ablation/E034_smoke, ends E034_SMOKE_DONE; full reuses smoke ckpt, ends E034_DONE). Untested (no torch locally). Smoke queued 12-02 at the end of chain logs/queue_chain_E032_E034.sh on GPUserver1 (log logs/queue_E034_smoke.log). Next: check smoke F1(knn) ≥ .90, then MODE=full.
## Results
(2026-12-10, .mem/results/E034.json; GPUserver1 results/graph_ablation/E034/20261210_031219; test-time ablation, not retrained without edges; F1 means over seeds 42-46)
| model | L | knn | none | random | knn−none (range) |
|---|---|---|---|---|---|
| GCN | 2 | .9709 | .9949 | .167 | −.0239..−.0243 |
| GCN | 3 | .9614 | .9952 | .028 | −.0333..−.0347 |
| GAT | 2 | .9845 | .9952 | .437 | −.0099..−.0114 |
| GAT | 3 | .9691 | .9949 | .187 | −.0152..−.0342 (bimodal knn: .961-.963 ×3, .980 ×2) |
Secondary: F1(knn) falls with L, F1(none) stays ~.995. knn→none changes .20-.60% of predictions, .6-4.5% of malicious (model×depth means). Random-neighbour F1 not monotone in L for GAT (.137/.437/.187).
## Verdict
P1 SUPPORTED: 0/20 cells exceed the bound; knn−none negative in 20/20. Reviewer (12-10): keep. Wording: "On UNSW (k=5, GCN/GAT, 5 seeds), test-time k-NN edges do not help at L=2-3 and lower F1 in 20/20 cells (−.010 to −.034); with K04, not a one-hop artefact. Harm grows with depth, consistent with, but not a test of, oversmoothing." Do not write "mild". Untested: retraining without edges at L2/L3.
