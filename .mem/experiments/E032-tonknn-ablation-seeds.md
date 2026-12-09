# E032 — tonknn-ablation-seeds
- Avenue A040 · claims C1a · D32 · follows K04, E007 (ToN GCN s42: knn .812 / none .814 / random .815). Host: GPUserver1 (E023/E005 ckpts and NetFlow-v3 data there; disk must be freed first, see STATE Open for Pedro).
## Hypotheses (written before runs; confirmatory, pre-registered 2026-12-02)
- P1: on ToN the k-NN graph is redundant over training seeds 42-46: F1(knn) − F1(none) ≤ max(.01, seed sd of F1(knn)) in ≥4/5 seeds. Falsified if knn − none > that bound in ≥3/5 seeds (graph helps on ToN → C1a restricted to UNSW).
## Change / config
- Config only: run_phase1-style training of GCN k=5 w1000 on nf-ton-iot-v3 for seeds 43-46 (01, --deterministic), then 06 on all 5 ckpts (--random-seeds 0 1 2 --save-window-counts). Output results/graph_ablation/E032. No new code.
## Contract (the agent may act alone only inside this block)
```yaml
contract:
  budget: {gpu_h: 5, max_relaunches: 2, max_sessions: 3}   # E032+E033 share ~9 GPU-h (D32)
  may_do_alone: [config/queue script, smoke test, deploy on GPUserver1, status, fetch, summarize, analyze]
  must_ask: [model/reward/metric definition change, baseline change, pre-registration edit,
             new avenue or off-strategy idea, docker rm/stop, any host other than GPUserver1, deleting anything outside data/graphs/*, paper/ edits]
  stop_when: [P1 decided, guardrail hit, 2 relaunches failed, budget spent, NaN/OOM twice, disk < 2 GB free]
  on_stop: write verdict + "Open for Pedro" in STATE.md; never start the next E### without a D#
```
## Success / guardrails
- Smoke: seed 43 trains, F1(knn) within .05 of E005 ToN GCN s42 (.812); else stop and ask.
## Status
IMPLEMENTED 2026-12-02, sha afde8c1, scripts/queue_E032.sh (MODE=smoke|full; reuses E005 s42 ckpt if present — only on GPUserver2; aborts if < 2 GB free). Not deployed: GPUserver1 still 3.4 GB free on 12-02 (nothing deleted yet). Smoke done 12-02 on GPUserver1: F1(knn) .812 vs ref .812 → pass. FULL launched 12-02 20:20 server clock in chain logs/queue_chain_E032_E034.sh (pid 3200770; E032 full → E033 full → E034 smoke), log logs/queue_E032.log.
## Results
(2026-12-09, .mem/results/E032.json; GPUserver1 results/graph_ablation/E032/20261203_221012; test-time ablation of the trained k-NN GCN, not retrained without edges)
| seed | knn | none | random (3 draws) | knn−none |
|---|---|---|---|---|
| 42 | .8123 | .8135 | .8150 | −.0012 |
| 43 | .8121 | .8134 | .7646 | −.0012 |
| 44 | .8215 | .8234 | .8826 | −.0019 |
| 45 | .8168 | .8182 | .8015 | −.0014 |
| 46 | .8092 | .8113 | .8514 | −.0021 |
sd F1(knn) .0045 → bound max(.01, sd) = .01. Removing edges changes 1.0-1.7% of predictions; random neighbours change 19-23% but do NOT collapse F1 (mean .823 vs knn .814; beats knn in s44/s46).
## Verdict
P1 SUPPORTED (5/5 seeds knn−none ≤ .01; sign negative in 5/5 but within the unpaired seed sd → "redundant", no harm claim). Reviewer (analysis-reviewer, 12-09): keep, revise K04 explicitly: on ToN the random graph does not collapse F1, so the near-copy mechanism of K04 is UNSW-only; ToN F1 is dominated by the operating point/drift (K10).
