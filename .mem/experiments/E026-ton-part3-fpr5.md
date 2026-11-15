# E026 ToN Part 3 rerun at 5% FPR on logits (A037, D25)
Status: ANALYSED 2026-11-15 — K15 PARTIAL (holds on GNN ip, not on MLP host-ip), K16 SUPPORTED (indicative, n=5). Run sha 21be76c, 5/5 seeds. Was: IMPLEMENTED 2026-11-12 (sha 76808ba; D25 confirmed by Pedro 11-12), smoke OK 11-12 (seed 42, 2 chunks, 3 steps: 5%-FPR logit thresholds and clean recall reproduce the E025 smoke on the same chunks; gnn_ip threshold identical), DEPLOYED 11-12 15:52 server clock on GPUserver1. Planned 2026-11-10. Serves C4 generality, K15/K16. Replaces the floored E024 (K18).
## Hypothesis
At a non-floored operating point, the CTU-13 findings replicate on ToN: (a) K15: joint ≈ best single attack at equal budget (G ≥ .03 in ≤1/5 training seeds); (b) K16: GNN-ip shaping effect Δ_A (β .5) varies across training seeds far more than across attack seeds.
## Change
- E024 grid unchanged (5 training seeds 42-46, attack seeds 0/1, β .1/.5, ρ 0/.5/1, delay off; E019 GNN-ip ckpts + results/E024_models caches, no refit).
- `--score-space logit`; operating point 5% FPR on TEST benign logits/margins (check whether 08 exposes the target FPR; add a flag if not, default 1% so E017-E024 stay reproducible).
## Config
Implementation: 08 gained `--target-fpr` (default 0.01, so E017-E024 unchanged); queue_E026.sh = queue_E024.sh + `--score-space logit --target-fpr 0.05`, outputs results/E026/seed_s. Output keys named `*_1pct_fpr` hold the value at the target FPR (config.json records target_fpr).
scripts/queue_E026.sh (copy of queue_E024.sh + the two flags); GPUserver1; ~6 GPU-h (unmeasured for ToN attacks beyond E024). Smoke: seed 42, 2 chunks, 3 steps.
## Success criterion
- Evaluable: clean recall at the operating point matches E025 (GNN .44-.48, MLP .48-.68); otherwise stop (bug).
- K15 replicated if G ≥ .03 in ≤1/5 seeds on GNN ip and S ≤ 0 on MLP host-ip in ≥4/5; refuted if G ≥ .03 in ≥3/5.
- K16 replicated (indicative, n=5) if the training-seed range of Δ_A (β .5) is ≥ 5× the attack-seed noise; refuted if within 2×.
## Caveats
Different operating point from CTU-13 (1% FPR): absolute deltas not comparable, clean recall caps Δ at ~.45 on GNN → also report Δ / clean recall. L1 from E024 still applies (pkt-size hist / IAT not recomputed).
## Results
Fetched: .mem/results/E026.json (GPUserver1 results/E026/seed_<s>/<ts>). Evaluable check (clean recall at 5% FPR on logits, attack seed 0 log lines): GNN ip .4787 / .4809 / .4757 / .4635 / .4368 (E025: .44-.48, ok); MLP host-ip .484/.627/.501/.682/.495; XGB host-ip .545/.701/.429/.638/.606; XGB plain .82-.824.
### Analysis (2026-11-15; Δ = clean recall − attacked recall at 5% FPR, mean of attack seeds 0/1, training seeds 42-46 in order)
| detector, β .5 | clean recall | Δ_A | Δ_B | Δ_C* | G | S(ρ.5) |
|---|---|---|---|---|---|---|
| GNN ip (white) | .479 .481 .476 .464 .437 | .008 .039 .001 .094 .009 | .121 .097 .108 .060 .175 | .121 .097 .108 .094 .175 | .000 ×5 | −.000 +.010 −.001 +.013 +.042 |
| MLP host-ip (white) | .484 .627 .501 .682 .495 | .001 .034 .055 .146 .104 | .168 .065 .247 .271 .168 | .168 .093 .247 .387 .168 | .000 .028 .000 .116 .000 | +.004 +.083 +.005 +.075 −.010 |
| XGB host-ip (transfer) | .545 .701 .429 .638 .606 | .003 .034 .045 .034 −.054 | −.281 −.178 −.395 −.223 −.202 | = Δ_A | .000 ×5 | −.003 +.010 −.003 +.033 +.054 |
| XGB plain (transfer) | .82 ×5 | .009 .030 .087 .260 .083 | 0 (no context) | .018 .156 .104 .288 .116 | .009 .126 .017 .027 .033 | ≈ G |
Attack-seed noise (max |seed0 − seed1|): Δ_A ≤ .0004 GNN, ≤ .0016 MLP; Δ_B ≤ .0016; S ≤ .008 (white), ≤ .012 (transfer).
- K15 rule: GNN ip G ≥ .03 in 0/5 (C* = max(A,B) to .0006; β .1 the same) → GNN part met. MLP host-ip S ≤ 0 in 1/5 at β .5 (3/5 at β .1), S > noise in 2/5 (s43, s45), G ≥ .03 in 1/5 (s45 .116 = 17% of clean recall; s43 .028) → MLP part NOT met. Refutation threshold (G ≥ .03 in ≥ 3/5) not reached on any detector (XGB plain 2/5). Verdict: PARTIAL. Joint ≈ best single on GNN ip on both datasets; the CTU-13 subadditivity on MLP host-ip does not replicate: on ToN shaping saturates early (s45 Δ_A .150 at β .25, .145 at β .5) and adds to decoys instead of competing with them.
- XGB plain G is not an interaction (decoys cannot change a context-free model, Δ_B = 0): the transferred shaping at half budget beats the full budget (s43: C .157 vs A ≤ .030 at every β ≤ .5) → non-monotone transfer from the MLP surrogate, as on CTU-13.
- K16 rule: GNN Δ_A β .5 training-seed range .093 (.001-.094; mean .030, sd .039) vs attack noise ≤ .0004 → ≫ 5× → replicated. In absolute terms the effect is small: 4/5 seeds ≤ .04 (≤ 8% of clean recall), s45 .094 (20%). Δ_B is also seed-dependent (.060-.175, ×2.9; noise .0016), and the best single attack flips with the seed (B in 4/5, A in s45). n = 5 Spearman of Δ_A with clean metrics: |ρ| ≤ .7, not interpretable.
- New on ToN: (1) injection, not shaping, is the stronger channel on GNN ip (Δ_B .112 vs Δ_A .030 seed-mean; CTU-13 the reverse, K15/K16). (2) MLP host-ip is not deterministic here: Δ_A β .5 .001-.146 (CV .84; CTU-13 CV .10), ρ with clean recall .6 (n=5). (3) Decoys backfire on XGB host-ip in 5/5 seeds at every budget (recall rises by .18-.40 at β .5; decoy alarm .66-.78; FPR .056-.064), same sign as E024. (4) Host-window recall barely moves on GNN ip (≤ .01 at β .5, all conditions; clean .74-.77): flow-level evasion does not hide the host.
- Caveats: attack run at 30 steps, 1 restart; the PGD strength check (100 steps / 3 restarts) exists only for CTU-13 (E020), so ToN Δ_A is a lower bound and the MLP G in s45 is not yet strength-checked. L1 (pkt-size histograms / IAT frozen) limits shaping. Operating point 5% FPR with clean recall .44-.68 (D25): absolute Δ not comparable with CTU-13. FPR under attack drifts (.039-.069). Summary keys named summary_hostwin (6-part keys in the json) were not analysed beyond (4).
## Verdict
(a) K15 on ToN: INCONCLUSIVE by the pre-set rule = partial replication (GNN ip yes 5/5; MLP host-ip no). (b) K16 on ToN: SUPPORTED (indicative, n=5), small absolute size. C4 wording must change from "separate evaluation suffices" to a per-detector statement. Follow-up A039 (ToN strength check on s43/s45) proposed.
