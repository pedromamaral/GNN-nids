# E### — <slug>
- Avenue A### · claims C# · D# · follows K#/E###. Host: <host from infra.md>.
## Hypotheses (written before runs; confirmatory → pre-register first)
- P1: <prediction>. Falsified if <criterion vs seed noise from conclusions.md REF>.
## Change / config
- Code behind a flag/config; baselines and earlier E### stay reproducible. Output dir <results/e###/>.
## Contract (the agent may act alone only inside this block)
```yaml
contract:
  budget: {gpu_h: <N>, max_relaunches: 2, max_sessions: <N>}
  may_do_alone: [implement behind flag, unit+smoke test, deploy on <host>, status, fetch, summarize, analyze]
  must_ask: [model/reward/metric definition change, baseline change, pre-registration edit,
             new avenue or off-strategy idea, docker rm/stop, any host other than <host>, paper/ edits]
  stop_when: [success criterion decided, guardrail hit, 2 relaunches failed, budget spent, NaN/OOM twice]
  on_stop: write verdict + "Open for Pedro" in STATE.md; never start the next E### without a D#
```
## Success / guardrails
- <checks>
## Status
## Results
## Verdict
