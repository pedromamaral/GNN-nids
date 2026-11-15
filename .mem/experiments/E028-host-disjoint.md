# E028 Host-disjoint check of the host-context gain (A035, D26 pending)
Status: RUN + FETCHED 2026-11-14 (sha 674c4a6; GPUserver2 results/E028.json -> .mem/results/E028.json). NOT ANALYSED (research-think analyze E028). Serves C3. Replaces the infeasible A035 filter on E022.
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
