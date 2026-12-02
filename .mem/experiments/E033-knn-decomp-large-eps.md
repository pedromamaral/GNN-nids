# E033 — knn-decomp-large-eps
- Avenue A041 · claims C1b · D32 · follows K05, E023 (ε ≤ .10, 5x5), E006 (ε up to .5, s42 pilot). Host: GPUserver1 (E023/E005 ckpts and NetFlow-v3 data there; disk must be freed first, see STATE Open for Pedro).
## Hypotheses (written before runs; confirmatory, pre-registered 2026-12-02)
- P1: at ε .15/.25 the k-NN structure effect and adaptive gain stay small on UNSW GCN+GAT: mean over 5 training × 2 attack seeds ≤ .02 for both, per model and ε. Falsified if either ≥ .02 at ε .25 for either model (C1b then stated for ε ≤ .15 / .10 only).
## Change / config
- Config only: TRAIN_MISSING=0 DATASETS=nf-unsw-nb15-v3 MODELS="gcn gat" TRAINING_SEEDS="42 43 44 45 46" ATTACK_SEEDS="42 43" EPSILONS="0.15 0.25" scripts/run_phase1.sh on the existing E023 ckpts (GPUserver1). Report via 05b → results/decomposition/E033.
## Contract (the agent may act alone only inside this block)
```yaml
contract:
  budget: {gpu_h: 4, max_relaunches: 2, max_sessions: 3}   # E032+E033 share ~9 GPU-h (D32)
  may_do_alone: [config/queue script, smoke test, deploy on GPUserver1, status, fetch, summarize, analyze]
  must_ask: [model/reward/metric definition change, baseline change, pre-registration edit,
             new avenue or off-strategy idea, docker rm/stop, any host other than GPUserver1, deleting anything outside data/graphs/*, paper/ edits]
  stop_when: [P1 decided, guardrail hit, 2 relaunches failed, budget spent, NaN/OOM twice, disk < 2 GB free]
  on_stop: write verdict + "Open for Pedro" in STATE.md; never start the next E### without a D#
```
## Success / guardrails
- Feature effect at ε .25 must be ≥ E023's ε .10 value (monotone); else flag (attack/budget bug).
## Status
DEPLOYED 12-02 20:20 server clock, FULL (no smoke: card has none) in chain logs/queue_chain_E032_E034.sh on GPUserver1 after E032 full, log logs/queue_E033.log, ends E033_DONE. IMPLEMENTED 2026-12-02, sha 4ef63ac, scripts/queue_E033.sh (MODE=smoke: GCN s42, atk 42, ε .25, 20 windows | full). Output results/E033_decomposition (outside results/decomposition so the E023 05b rglob never mixes grids). All 10 E023 ckpts present on GPUserver1. Next: deploy E033 smoke after E032 smoke (same GPU).
## Results
## Verdict
