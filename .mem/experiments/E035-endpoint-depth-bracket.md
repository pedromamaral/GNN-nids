# E035 — endpoint-depth-bracket
- Avenue A043 · claims C2 · D33 · follows K14, E014/E016/E018 (L=2: E-GraphSAGE ip .855 vs MLP host-ip cw .953 PR-AUC). Host: GPUserver2 (CTU-13 only there; after E030).
## Hypotheses (written before runs; confirmatory, pre-registered 2026-12-02)
- P1: the C2 rule holds at depth 1 and 3: for each L∈{1,3}, E-GraphSAGE ip cwbal does NOT beat the best class-weighted tabular host-ip detector on CTU-13 PR-AUC. Falsified if, for some L, GNN − max(MLP host-ip cw, XGB host-ip cw) ≥ max(.02, 2× pooled seed sd) in 5/5 seeds AND the 95% block-bootstrap CI (07, 10 windows/block) excludes 0.
- Secondary (report, no verdict): PR-AUC vs L (1,2,3) with L=2 from E016; isolated key not rerun.
## Change / config
- Config only: 01 --dataset ctu13 --graph endpoint --model egraphsage --node-key ip --window-size 10000 --epochs 50 --class-weight balanced --hidden-layers {1,3} --seed 42-46 --deterministic (E014 settings), 06 --save-scores --scores-only per depth, 07 --gnn L1=… --gnn L3=… --tab plain_cw / hostip_cw (E018 scores) --target ip. Output results/E035_gnn_L{1,3}, results/E035_threshold_free.json.
## Contract (the agent may act alone only inside this block)
```yaml
contract:
  budget: {gpu_h: 10, max_relaunches: 2, max_sessions: 3}
  may_do_alone: [config/queue script, smoke test, deploy on GPUserver2 (CTU-13 only there; after E030), status, fetch, summarize, analyze]
  must_ask: [model/reward/metric definition change, baseline change, pre-registration edit,
             new avenue or off-strategy idea, docker rm/stop, any host other than GPUserver2 (CTU-13 only there; after E030), deleting anything outside data/graphs/*, paper/ edits, depth L≥4]
  stop_when: [P1 decided, guardrail hit, 2 relaunches failed, budget spent, NaN/OOM twice, disk < 2 GB free]
  on_stop: write verdict + "Open for Pedro" in STATE.md; never start the next E### without a D#
```
## Success / guardrails
- Smoke: L3 seed 42 clean PR-AUC ≥ .5 and recall@1%FPR ≥ .5 (as E030); else stop and ask.
## Status
IMPLEMENTED 2026-12-02 (sha 1cdaab9): scripts/queue_E035.sh, config-only (MODE=smoke: L3 s42 + scores → results/E035/smoke, ends E035_SMOKE_DONE; full ends E035_DONE). L1 dirs have no _L tag, so trained L1 ckpts are listed in results/E035_ckpts_L1.txt. Untested (no torch locally). Next: deploy smoke on GPUserver2 after E030.
## Results
(2026-12-10, .mem/results/E035.json; GPUserver2 results/E035_threshold_free.json; PR-AUC, seeds 42-46, block-bootstrap over windows)
| model | per seed | mean (sd) | gap vs MLP host-ip cw | CI95 | positive |
|---|---|---|---|---|---|
| GNN ip L1 | .893/.878/.867/.862/.718 | .843 (.071) | −.086 (−.064 without s46) | [−.167, −.028] | 0/5 |
| GNN ip L3 | .862/.836/.801/.827/.804 | .826 (.025) | −.104 | [−.202, −.033] | 0/5 |
| MLP host-ip cw | .931/.921/.943/.961/.892 | .930 (.026) | | | |
L2 reference .855 (E016). Vs XGB host-ip cw (.824): L1 +.019 [−.027, .088], L3 +.002 [−.048, .064] = no effect. F1@.5 edge over MLP cw n.s. (both CIs include 0).
Card slip (pre-registration text left as is): ".953 MLP host-ip cw" is the unweighted MLP (E016); cw is .929 (E018). The rule names cw, so .930 is used.
Per test scenario: L1 is ≥ the MLP in scenario 0 and clearly below in 1 and 2.
## Verdict
P1 SUPPORTED: neither depth meets the falsifier (0/5 positive). Reviewer (12-10): keep. Wording: "On CTU-13, E-GraphSAGE ip does not beat a class-weighted host-ip MLP on PR-AUC at 1, 2 or 3 layers (5 seeds each; L1 gap magnitude uncertain because of s46)." Do NOT write: "no depth effect" (L3<L1 in 4/5, only s46 flips it; unresolved at n=5); "below tabular" (≈ XGB host-ip); "one-hop GNN = host context learned worse" (inputs differ: L1 has no own-flow skip and no counts).
