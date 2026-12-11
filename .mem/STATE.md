# STATE — 2026-12-11 (E030 P2 analysed, accepted; F5/T5 updated)
Branch main · Phase: paper (writing next). Publishability: closers done → write (C&S).

## Just done (12-11)
- D36: experiments frozen, writing started; strategy rev 2 (A044 next, A013 parked); K20 added.
- E030 P2 = MIXED accepted; F5 (new panel b) and T5 (E-ResGAT column) updated; paper-text.md updated.

## Earlier (12-10)
- paper wording fixed in memory (D35): new .mem/paper-text.md (claims, F1-F5 captions, K16 positioning, limitations, Elsevier AI policy); paper/project/strategy/conclusions corrected. New novelty threat for K16: arXiv 2606.24219.
- figures: F1-F5 scripts + PDFs in paper/figs (metadata-free, per Pedro; no co-author trailer on the figure commit). Tables T1-T6 also done (paper/figs/out/t*.tex). Found: CTU-13 has 36 features, not 44 (the paper must say so); Part 3 attack runs use UNWEIGHTED tabular models while F3 uses class-weighted ones (stated in captions).
- analyze E035 (reviewer-checked): P1 SUPPORTED, GNN ip does not beat MLP host-ip cw at L=1/3 (PR-AUC .843/.826 vs .930); K14 extended. Pedro OK'd fix + 1 relaunch of the E030 ensemble.
- analyze E034 (reviewer-checked): P1 SUPPORTED, k-NN graph does not help at L=2-3 (knn−none −.010..−.034, 20/20); K04 extended.
- fix tools/summarize_run.py (depths were averaged together); D34 (Pedro's decisions).

## Earlier (12-09)
- analyze E030/E032/E033 (reviewer-checked): E032 P1 SUPPORTED (ToN knn−none −.001..−.002, K04 revised: random does not collapse on ToN, mechanism UNSW-only). E033 P1 SUPPORTED (ε.15/.25 structure ≤.0035, adaptive ≤.0056; K05 → ε ≤ .25). E030 P1 SUPPORTED (E-ResGAT .820 < MLP host-ip .930); P2 INCONCLUSIVE (D31 ensemble transfer never queued; white-box CV .47 but ρ .89 with clean recall). Eval-case lines pending Pedro's OK.
- fetch: E030 07 step had crashed (label bugs, fixed 1091fe2/74cc6be, also in queue_E035.sh) → rerun alone (relaunch 2/2). Results committed.
- deploy E034 FULL (GPUserver1, logs/queue_E034.log) and E035 SMOKE (GPUserver2, logs/queue_E035_smoke.log), 12-09.

## Earlier (details in LEDGER/conclusions/decisions)
- 12-02: D29-D33, E031 → K16 revised, E030/E032-E035 implemented and deployed. 12-01 E029 → D28. 11-15 E026/E028 → K17-K19, D26/D27.

## Active runs
- E036 SMOKE, GPUserver2, launched 12-11 12:51, logs/queue_E036_smoke.log (D37). Another project's maddpg-E042-smoke containers run there too: do not touch.

## Open for Pedro
- Elsevier requires AI use to be declared (Methods for code/analysis/plots; section before references for text): decide wording. paper-text.md, last section.
- CLAUDE.md line 22 says 44 features: correct only for NetFlow-v3 (CTU-13: 36). Not edited.
- Code release: README still the dissertation's; licence, tag, .mem/ visibility, João's agreement.
- Clear the graph cache on GPUserver2 (WAIT until E036_DONE): `ssh GPUserver2 'cd ~/GNN-nids && GPU=0 scripts/container.sh run "rm -rf data/graphs/*"'` (hook blocks the agent).
- FYI: agent hand-edited generated .mem/results/E030.json on 12-09 (removed 2 junk run entries, set status), against the harness rule; no metric values changed.
- GPUserver1 disk (8.3 GB free 12-02). Other users' data: /home/gmartins 7.4 G + vsc-maddpgroutinggnn-* images + stopped container exciting_lumiere (6.8 G); /home/mchen unknown (needs sudo du); /home/goncalo 11 G — confirm owner. Own candidates: ~/.MathWorks/ServiceHost (4.5 G), ~/netslice-drl/results (2.8 G, if backed up), old gnn logs (≤478 M), results/E019_tab_*/E019_gnn_* (~470 M). E023 ckpts NEEDED (E033).
- Delete results/E031/smoke/ on GPUserver2.

## Open problems
- Undiagnosed: ToN benign tail (K18); K16 novelty: positioned in paper-text.md, Filardo (arXiv 2606.24219) to be read in full.

## EXACT next step
E036: if the smoke passes (PR-AUC and recall@1%FPR ≥ .5) launch MODE=full → fetch results/E036_threshold_free.json → reviewer-checked verdict (P1 in the card) → revise pitfall2.tex 'Scope of the Result'. Then Introduction, Related Work, Discussion, Conclusions, Abstract. Build: pdflatex + bibtex in paper/, output outside the repo.
