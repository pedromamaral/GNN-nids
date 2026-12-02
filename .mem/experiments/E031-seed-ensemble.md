# E031 — seed-ensemble
- Avenue A036 · claims K16 (→ recommendation), C4 · D29, D30 · follows K16/E021. Host: GPUserver2 (30 GB free 11-15).
## Hypotheses (written before runs; pre-registered 2026-12-02)
- P1 (mitigation): an ensemble of 5 E-GraphSAGE ip cwbal seeds (mean logit), attacked white-box, is less vulnerable to shaping than a typical single seed. Supported if Δ_A β.5 of all 3 disjoint ensembles (42-46, 47-51, 52-56) < median single-seed Δ_A β.5 from E021 (same flows, budget, 1% FPR threshold set on the ensemble's own test-benign logits) by more than attack noise (.006). Refuted if ≥ 2/3 ensembles ≥ median → "ensembling does not remove the lottery" (still reported).
- P2 (stabilisation, indicative, n=3): sd of Δ_A β.5 across the 3 ensembles ≤ half the single-seed sd (.18/2 = .09).
- Secondary (report): clean recall@1%FPR and PR-AUC of each ensemble vs its members; Δ_B and joint G for ρ .5; Δ_A of ensemble-crafted attacks on each member (transfer) and of the most vulnerable member's attack on the ensemble.
## Change / config
- Ensemble wrapper (mean of member logits) behind a flag in 08 (`--ensemble-ckpts`), same graph/windows for all members; single-model path untouched.
- Pre-check: E021 GNN ckpts for seeds 42-56 exist on the server (E014 for 42-46). If any are missing → must_ask (retraining ≈ 5 GPU-h).
- Grid: 2 attack seeds, β .1/.5, ρ 0/.5/1 (+ budget-matched A/B for S, as E021; ρ 1 added so G = joint − best single uses the same B as E021), delay off, 30 steps/1 restart; strength check on ensemble 1 at β .5 (100 steps, 30×3 restarts).
- Output results/E031/.
## Contract (the agent may act alone only inside this block)
```yaml
contract:
  budget: {gpu_h: 10, max_relaunches: 2, max_sessions: 3}   # E030+E031 share 35 GPU-h total (D30)
  may_do_alone: [implement behind flag, unit+smoke test, deploy on GPUserver2 (GPUserver1 if GPUserver2 is busy), status, fetch, summarize, analyze]
  must_ask: [retraining missing ckpts, model/reward/metric definition change, baseline change, pre-registration edit,
             new avenue or off-strategy idea, docker rm/stop, deleting anything outside data/graphs/*, paper/ edits]
  stop_when: [P1 decided, guardrail hit, 2 relaunches failed, budget spent, NaN/OOM twice]
  on_stop: write verdict + "Open for Pedro" in STATE.md; never start the next E### without a D#
```
## Success / guardrails
- Unit test: ensemble of 1 member reproduces that member's E021 clean recall and Δ_A (±.006).
- Strength check: Δ change ≤ .01; else stop and ask (averaging can mask gradients).
## Status
PLANNED 2026-12-02 (D30). IMPLEMENTED 2026-12-02, sha 5ec810e: 08 `--ensemble-checkpoints` (EnsembleGNNDetector, mean logit, white-box 'gnn_ens'; members as transfer targets 'gnn_s<seed>') + `--families gnn`; tests/test_context_attack.py::TestEnsembleDetector; scripts/queue_E031.sh (MODE=check|smoke|full; scaler from E020_models/seed_42; outputs results/E031/{ens_42,ens_47,ens_52,strength_steps100,strength_restarts3}). Pre-check on GPUserver2 12-02: all 15 ckpts + scaler present (no retraining). Not implemented: most-vulnerable-member attack transferred to the ensemble (secondary). Queue has no data/graphs cleanup (hook) → Pedro. SMOKE OK 12-02 on GPUserver2 (sha 5321c9f): 19 tests pass; 1 chunk, 3 steps, β .5, ρ 0/1 → all outputs written (rows, summary*, clean_stats, config); ensemble + 5 member thresholds and transfer rows present. First smoke (ρ 0 only) crashed in summarize (needs ρ 1) — smoke-grid artefact, full grid has ρ 1.
## Results
- FETCHED 12-02 → .mem/results/E031.json, labels ens_42, ens_47, ens_52, steps100_ens42, restarts3_ens42 (dirs results/E031/<label dir>/20261202_*). Queue wall clock ~1.9 h (budget 10 GPU-h). Not yet analysed.
## Verdict
