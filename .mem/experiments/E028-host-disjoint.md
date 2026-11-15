# E028 Host-disjoint check of the host-context gain (A035, D26)
Status: RUN + FETCHED 2026-11-14 (sha 674c4a6; GPUserver2 results/E028.json -> .mem/results/E028.json). ANALYSED 2026-11-15: MLP SUPPORTED, XGB INCONCLUSIVE (no gain on this split to test; literal kill rule fires). Serves C3. Replaces the infeasible A035 filter on E022.
## Why not E022
Every infected host in the E022 test captures (.165 in 6/7/8/12; .191/.192 in 12) is a bot host in train (raw labels, GPUserver2). A host-disjoint filter leaves ~0 positives.
## Hypothesis
The host-context gain does not come from reusing infected hosts seen in training: on the default split (train 1-8 infects only 147.32.84.165; test 9/10 infect nine further hosts .191-.209), host-ip models beat plain on bot flows of UNSEEN hosts too.
## Change
experiments/09_host_disjoint.py (new, saved scores only, no retraining): PR-AUC / ROC-AUC on seen = benign + bots of hosts that are bot hosts in train; unseen = benign + bots of other internal hosts. Sources: E016 GNN ip/isolated, E018 cw tabular plain/host-ip (XGB, MLP), 5 seeds. Alignment of score dumps to raw test flows is checked (labels identical) before anything is computed.
## Config
scripts/queue_E028.sh on GPUserver2; CPU, minutes.
## Success criterion (set before running; kill rule from strategist rev 1)
- Supported: PR-AUC gap (host-ip − plain) on UNSEEN-host bots ≥ .10 in 5/5 seeds for XGB and MLP.
- Refuted (C3 = host reuse, rewrite): gap < .10 on unseen hosts (seed-mean) for either.
- Caveats set in advance: PR-AUC depends on prevalence, so compare gaps and ROC-AUC, not levels across subsets; seen-host bots are .165 only; this tests seen family on unseen hosts, E022 unseen family on seen hosts; no cell is both. No bootstrap CI (9 unseen hosts, one capture pair).
## Results
Raw output, no interpretation yet. Test flows 5,322,448: benign 4,991,106, bots seen-host (.165) 72,374, unseen-host (.191-.209, 9 hosts) 258,968, external 0. Labels identical to raw. PR-AUC seed-mean (seen / unseen): MLP host-ip .850/.907, MLP plain .465/.708, XGB host-ip .576/.800, XGB plain .545/.783, GNN ip .445/.848. ROC-AUC unseen: MLP host-ip .993, plain .953, XGB host-ip .961, plain .974, GNN ip .995.
Gap host-ip − plain (same model), PR-AUC, mean [seed range]: MLP seen +.385 [.295,.500], unseen +.199 [.156,.240], all +.195 [.160,.236]; XGB seen +.032 [−.002,.106], unseen +.017 [−.041,.050], all +.018 [−.036,.050].
Pre-set criterion check: MLP unseen ≥ .10 in 5/5 seeds (met); XGB unseen +.017 < .10 (kill rule would fire for XGB; the XGB gap on the WHOLE default split is already +.018, so it does not originate from the host split). Needs analyze.
### Analysis (2026-11-15; seeds 42-46 in order)
| gap, PR-AUC | seen host (.165) | unseen hosts (9) | all | ROC-AUC gap seen / unseen |
|---|---|---|---|---|
| MLP host-ip − plain | +.385 (5/5 ≥ .295) | +.199 (.193 .173 .236 .240 .156) | +.195 | +.039 / +.040 |
| XGB host-ip − plain | +.032 (4/5 > 0) | +.017 (.025 .010 −.041 .050 .040) | +.018 | −.006 / −.012 |
| GNN ip − isolated | +.113 (4/5 > 0) | +.278 (5/5 ≥ .228) | +.262 | +.079 / +.085 |
| GNN ip − XGB plain | −.099 (0/5) | +.064 (5/5) | +.049 | +.012 / +.021 |
| MLP host-ip − GNN ip | +.405 (5/5) | +.060 (5/5) | +.074 | +.009 / −.001 |
Seed sd of PR-AUC: XGB plain .001, XGB host-ip .036-.043, MLP host-ip .032-.067, GNN ip .013-.041.
- MLP: the gain survives on hosts never seen as bots (+.199, 5/5 ≥ .156; rule met), and the prevalence-free ROC-AUC gap is the same on seen and unseen hosts (+.039 / +.040) → the MLP host-context gain is not reuse of the training bot host.
- XGB: unseen gap +.017 is within the host-ip seed sd (.036) and the rule (< .10) fires literally. The test is uninformative for XGB rather than a refutation: class-weighted XGB host-ip gains nothing in ranking on this split on ANY subset (seen +.032, all +.018; ROC-AUC gap negative), so there is no gain whose origin could be host reuse. The rule assumed a ≥ .10 gain existed on the default split. Consequence: E022's XGB +.552 (unseen families, seen hosts) has no host-disjoint counterpart.
- GNN ip: host aggregation also works on unseen hosts of seen families (ip − isolated +.278, ROC-AUC .995 = MLP host-ip .993), in line with K14 (GNN gain = host context). It loses to plain XGB on the seen host (−.099, 0/5) and wins on unseen (+.064, 5/5).
- Caveats: seen vs unseen is confounded with capture (the .165 bots and the nine other hosts are not spread evenly over test captures; not separable from the json); PR-AUC levels are not comparable across subsets (72,374 vs 258,968 positives), only gaps and ROC-AUC; 9 unseen hosts in one subnet, similar flow counts (26-31k each); no CI.
## Verdict
MLP host-ip: SUPPORTED (5/5). XGB host-ip: INCONCLUSIVE (no gain to attribute; pre-set kill rule fires by the letter). C3 after A035: "host context generalises to unseen hosts (MLP, seen families) and to unseen families (XGB and MLP, seen hosts); no cell is both; XGB evidence is family-disjoint only."
