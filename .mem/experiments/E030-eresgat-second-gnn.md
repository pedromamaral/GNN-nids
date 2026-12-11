# E030 — eresgat-second-gnn
- Avenue A034 · claims C2, K16 generality · D29, D30 · follows K14/E016 (C2 rule), K16/E021 (seed lottery). Host: GPUserver1 or GPUserver2 (whichever is free; GPUserver1 disk ~2 GB → delete E027 ckpts first only with Pedro's OK).
## Hypotheses (written before runs; confirmatory, pre-registered 2026-12-02)
- P1 (C2 on a 2nd architecture): E-ResGAT ip cwbal on CTU-13 default split does NOT beat tabular host context on PR-AUC. Falsified (topology helps) if, on seeds 42-46, E-ResGAT − max(MLP host-ip cw, XGB host-ip cw) PR-AUC ≥ max(.02, 2× pooled seed sd) in 5/5 seeds AND the 95% block-bootstrap CI (07, 10 windows/block) excludes 0. Reference: E-GraphSAGE ip .855 vs MLP host-ip .953 (K14).
- P2 (K16 on a 2nd architecture): shaping robustness is seed-dependent and unpredictable. Supported if, over 15 training seeds (42-56), CV(Δ_A β.5) ≥ .3 AND range ≥ 5× attack-seed noise AND max |Spearman| over the same clean predictors as E021 (K16: recall@1%FPR, recall@.5, test PR-AUC, logit margin, val F1, val ROC-AUC; take the exact list from E021.json) < .6. Refuted if CV < .3 (→ K16 is E-GraphSAGE-specific; say so in the paper). Mixed otherwise.
- P2 amendment (D31, 2026-12-02, before any E030 run): Δ_A per seed for P2 = max(white-box Δ_A, Δ_A of the attack crafted on the 5-seed E-ResGAT mean-logit ensemble that contains the seed, scored on that member); ensembles 42-46 / 47-51 / 52-56 (08 --ensemble-checkpoints, E031). CV, range and Spearman computed on this max; white-box-only values reported alongside. Reason: E031 showed white-box PGD is masked on robust E-GraphSAGE seeds (K16).
- Secondary (report, no verdict): E-ResGAT vs MLP host-ip paired Δ_A (E021 MLP numbers, seeds 42-56); joint gain G and S per seed (K15 check on a 2nd GNN).
## Change / config
- New model `eresgat` (edge features, multi-head attention, residual) behind a model flag in the endpoint pipeline (01) and the Part 3 attack (08); E-GraphSAGE path untouched. Training as E014: cwbal, 50 ep, w10k, ip node key.
- Clean metrics: 06/00 --save-scores + 07 block bootstrap vs E018 cw tabular scores (same flows).
- Attack grid = E021: 2 attack seeds, β .1/.5, ρ 0/.5/1, delay off, 1% FPR test-benign threshold, 30 steps/1 restart; MLP via E021 cache (no retraining).
- Strength check on seed 42: 100 steps and 30×3 restarts, β .5 (E029 style).
- D31: 3 ensemble runs as E031 (`--ensemble-checkpoints`, `--families gnn`, scaler from E020_models/seed_42; requires build_model to support eresgat); ~2 GPU-h extra, within budget.
- Output results/E030/; delete data/graphs/* after the batch.
## Contract (the agent may act alone only inside this block)
```yaml
contract:
  budget: {gpu_h: 25, max_relaunches: 2, max_sessions: 4}   # E030+E031 share 35 GPU-h total (D30)
  may_do_alone: [implement behind flag, unit+smoke test, deploy on GPUserver1 or GPUserver2, status, fetch, summarize, analyze]
  must_ask: [model/reward/metric definition change, baseline change, pre-registration edit,
             new avenue or off-strategy idea, docker rm/stop, deleting anything outside data/graphs/*, paper/ edits,
             architecture choices that deviate from published E-ResGAT beyond adapting to our edge features]
  stop_when: [P1 and P2 decided, guardrail hit, 2 relaunches failed, budget spent, NaN/OOM twice]
  on_stop: write verdict + "Open for Pedro" in STATE.md; never start the next E### without a D#
```
## Success / guardrails
- Smoke: seed 42 clean PR-AUC ≥ .5 and recall@1%FPR ≥ .5; else stop and ask (degenerate like K09 before cwbal).
- Strength check: Δ change ≤ .01 at 100 steps / 3 restarts; else stop and ask (attack under-optimised for the new arch).
- Seed noise reference: E-GraphSAGE PR-AUC sd .02 (K17), attack noise ≤ .006 (K16).
## Status
IMPLEMENTED 2026-12-02, sha e7b97b9, NOT smoke-tested (no torch locally). Code: src/models/eresgat.py (EResGAT_NIDS: 2 layers, 4 heads, attention + values from [h_u||e_uv], residual + LayerNorm), `--model eresgat` in 01/06 (08 loads via 06.build_model), tests/test_endpoint_graph.py::TestEResGAT, scripts/queue_E030.sh (MODE=smoke|full). Next: research-do deploy E030 MODE=smoke (pytest + seed 42 train + scores; check guardrail PR-AUC/recall >= .5), then full. No rm of data/graphs in script (hook): cleanup under Open for Pedro.
## Results
(2026-12-09, .mem/results/E030.json; GPUserver2 results/E030/seed_*, strength_*, results/E030_threshold_free.json. 07 step crashed in the full queue (--target/--pairs label bug, fixed 1091fe2/74cc6be) and was rerun alone 12-09 = relaunch 2/2. NOTE: the D31 ensemble-transfer attack was never in queue_E030.sh → amended P2 quantity not measured.)
- P1, PR-AUC (07, seeds 42-46): E-ResGAT ip .820 (.889/.784/.841/.766/.821; seed sd ≈.048, 2.4× E-GraphSAGE) vs MLP host-ip cw .930, XGB host-ip cw .824, XGB plain cw .807, MLP plain cw .734. Gap vs best (MLP host-ip): −.042/−.137/−.101/−.196/−.071, mean −.109, CI95 [−.162, −.054], 0/5 positive. vs XGB host-ip −.004 (CI [−.034, .052]) = no effect.
- P2, white-box per-flow Δ_A β.5 (`white/` keys; mean of attack seeds 0/1), 15 seeds: mean .331 sd .154 CV .47, range .097-.582 (×6), attack noise ≤ .0022. Spearman vs clean predictors: recall@1%FPR .89, recall@.5 .73, test PR-AUC .83, logit margin .71, val F1 .27, val ROC-AUC −.01 → max .89.
- Confound: clean recall@1%FPR .17-.98 (sd .244; K16 E-GraphSAGE .924±.021) and Δ_A ≤ clean recall. Exploratory (post hoc): relative Δ_A = Δ_A / clean recall: CV .29, range .23-.79, Spearman ≈0 with all predictors.
- Strength check pass: s42 Δ_A .5368 → .5364 (100 steps) / .5383 (3 restarts).
- Secondary: MLP host-ip Δ_A (mean .539) > E-ResGAT in 13/15 pairs (consistent with K16).
- FLAG: s49 / s56 near-degenerate (PR-AUC .468/.412, recall@1%FPR .31/.17), below the smoke guardrail (≥ .5) that only s42 was checked against. P1 seeds 42-46 all ≥ .5.
## Verdict
- P1 SUPPORTED: a second endpoint GNN does not beat tabular host context (−.109 vs MLP host-ip, CI excludes 0). Scope: E-ResGAT is weaker and less stable than E-GraphSAGE (.820 vs .855; 2.4× seed sd), so this is a weak extra test of C2, not proof that topology never helps.
- P2 INCONCLUSIVE (superseded 12-11 → MIXED, see P2 update): the registered quantity (max of white-box and ensemble transfer, D31) was not measured. White-box alone → MIXED by rule (CV .47 and range ×6 met; max |Spearman| .89 ≥ .6), driven by the unstable clean operating point rather than by hidden robustness at matched clean recall. K16 neither replicated nor refuted on E-ResGAT; do NOT write "E-GraphSAGE-specific". Missing cells: (a) 3 ensemble-transfer runs (08 --ensemble-checkpoints, 42-46/47-51/52-56); (b) matched-recall subset or recall-residualised Δ_A (would be a pre-registration edit → Pedro).
- Reviewer (analysis-reviewer, 12-09) agreed; added recall@.5 to the predictor list, the s49/s56 flag, and the P1 scope note.

### P2 update (2026-12-11, ensemble transfer fetched: E030.json labels ens_42/47/52) — ACCEPTED by Pedro 2026-12-11
- Max(white-box, transfer) Δ_A β.5, seeds 42-56: .536 .289 .544 .153 .270 .362 .268 .211 .582 .465 .401 .456 .100 .268 .134. Mean .336, CV .46, range .100-.582 (width .48 vs attack noise ≤ .0022). Transfer adds ≤ .030 over white-box (losses remain lower bounds). Spearman: recall@1%FPR .89, PR-AUC .83, recall@.5 .73, logit margin .71, val F1 .27, threshold .18, val ROC-AUC −.01.
- Rule: CV and range met, max |Spearman| .89 ≥ .6 not met → **P2 MIXED** (replaces the INCONCLUSIVE above).
- Interpretation: raw loss varies with the seed and tracks clean recall, which bounds it. Clean recall is unstable (.17-.98), so both the CV and the ρ results are confounded: E030 neither confirms nor refutes K16 at matched recall. Do NOT write "seed dependence replicates" or "E-GraphSAGE-specific". Post hoc: loss/recall CV .28; recall ≥ .84 only (n=6) CV .16.
- Flag: 4/15 seeds have clean recall < .5 (s45 .482, s49 .311, s54 .421, s56 .171), not only s49/s56. All kept (D34).
- MLP host-ip loses more in 13/15 pairs (secondary; confounded by recall and class weighting).
- Reviewer (12-11): keep MIXED, reworded as above.
