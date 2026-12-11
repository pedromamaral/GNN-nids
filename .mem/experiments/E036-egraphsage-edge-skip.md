# E036 — egraphsage-edge-skip
- Avenue A046 · claim C2 · D37 · follows K14, K20, E014/E016/E018. Host: GPUserver2 (CTU-13 only there).
## Hypotheses (written before runs; confirmatory, pre-registered 2026-12-11)
Question: is E-GraphSAGE below MLP+host on CTU-13 only because its classifier never sees the flow's own features (K20)?
Quantity: gap = PR-AUC(E-GraphSAGE ip + own-flow features) − PR-AUC(MLP host-ip cw, E018, mean .929), seeds 42-46, 95% block-bootstrap CI of the seed-mean gap (07, 10 windows/block).
- P1 (C2 holds beyond the missing features): gap < 0 in 5/5 seeds AND CI upper bound < 0 → SUPPORTED.
- REFUTED (C2 wrong on CTU-13, rewrite pitfall 2): gap ≥ max(.02, 2× pooled seed sd) in 5/5 seeds AND CI lower bound > 0.
- Otherwise INCONCLUSIVE (parity not excluded): the paper keeps "does not exceed" and says the missing own-flow features can explain the gap.
- Secondary (no verdict): gap vs XGB host-ip cw, vs E-GraphSAGE ip (E016; what the features add), vs isolated.
## Change / config
- `--model egraphsage_skip` (EGraphSAGE_NIDS(edge_skip=True)): classifier on [h_u || h_v || e_uv] (Chang & Branco, arXiv 2111.13597, Eq. 5). Rest as E014: ip, w10000, 50 epochs, cwbal, L2. Our message passing also aggregates neighbour states, unlike the published model.
- 06 scores → 07 vs E018 cw tabular and E016 GNN scores. Output results/E036_gnn_skip, results/E036_threshold_free.json. Default model untouched.
## Contract (the agent may act alone only inside this block)
```yaml
contract:
  budget: {gpu_h: 10, max_relaunches: 2, max_sessions: 3}
  may_do_alone: [implement behind flag, unit+smoke test, deploy on GPUserver2, status, fetch, summarize, analyze]
  must_ask: [model/reward/metric definition change, baseline change, pre-registration edit, attacks on this model, ToN or other datasets,
             new avenue or off-strategy idea, docker rm/stop, any host other than GPUserver2, paper/ edits that change C2]
  stop_when: [P1 decided, guardrail hit, 2 relaunches failed, budget spent, NaN/OOM twice, disk < 2 GB free]
  on_stop: write verdict + "Open for Pedro" in STATE.md; never start the next E### without a D#
```
## Success / guardrails
- Smoke: unit tests pass; seed 42 clean PR-AUC ≥ .5 and recall@1%FPR ≥ .5; else stop and ask.
## Status
DONE 2026-12-11 (GPUserver2, ~3.5 h, 0 relaunches). All 5 seeds on ecb6018 (the f1c7e83 in E036.json for seed 42 is a clock-skew artefact of summarize_run; server pulled ecb6018 before launch).
## Results
PR-AUC, CTU-13 test, seeds 42-46 (.mem/results/E036.json): own-features GNN .907 .922 .839 .927 .802, mean .879; MLP host-ip cw mean .929.
- vs MLP host-ip cw: -.024 +.001 -.104 -.034 -.090, mean -.050, window-bootstrap CI [-.137, -.009].
- Secondary: vs XGB host-ip cw +.055 [.017, .103] 4/5; vs E-GraphSAGE ip +.024 [-.006, .058] 3/5; vs isolated +.286 [.149, .450] 5/5; F1@.5 vs MLP host-ip cw +.082 [-.015, .187] 5/5.
- Caveats: the CI resamples windows only (5 seeds fixed), so it omits training variance; seed spread is large (best checkpoint at epoch 5 in the two worst seeds); own features enter one linear layer (no interaction with the host states).
## Verdict
P1 INCONCLUSIVE (reviewer-checked 12-11, pending Pedro): below in 4/5 seeds, tied in seed 43, so neither SUPPORTED nor REFUTED. Consequence fixed in advance: keep 'does not exceed'; the missing own-flow features can explain the gap. C2 unchanged.
