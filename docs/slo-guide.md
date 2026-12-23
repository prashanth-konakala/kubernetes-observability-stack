# SLO Guide

## Terms, plainly

- **SLI** — the measurement. Example: fraction of requests that succeed.
- **SLO** — the target. Example: 99.9% success over a rolling 30 days.
- **Error budget** — the allowed failure: 0.1% in that example. Budget is
  *permission to ship fast*; when it is spent, reliability work comes first.

## Choosing a good SLI

1. Measure at the user boundary (load balancer / API gateway / client), not
   deep inside a component users never see.
2. Prefer ratios of good events to valid events — they compose and alert well.
3. Cover availability *and* latency: "99% of requests succeed **and** return
   in under 500 ms" is one honest SLI pair.
4. Exclude events users cannot cause or notice only with extreme care;
   exclusions are where SLOs go to be gamed.

## Setting the target

Start from current performance, not aspiration. If you run at 99.5% today,
an SLO of 99.9% pages constantly and teaches people to ignore it. Set the
SLO slightly above demonstrated performance, tighten as the system improves,
and price the last nine honestly — each extra nine costs roughly 10x.

## Burn-rate alerting (what monitoring/slo-alerts.yaml does)

Alert on *how fast the budget is being spent*, over two windows at once:

| Burn rate | Long window | Short window | Meaning | Severity |
|---|---|---|---|---|
| 14.4x | 1h | 5m | 2% of budget in 1 hour | Page |
| 6x | 6h | 30m–1h | 5% of budget in 6 hours | Ticket / urgent |
| 3x | 24h | 2h | Slow leak | Ticket |
| 1x | 3d | 6h | Exactly on budget pace | Review |

The short window confirms the problem is still happening, so alerts resolve
quickly when the incident ends instead of lingering.

## Error-budget policy (agree this before you need it)

- Budget healthy: ship features, run experiments.
- Budget < 25% remaining: reliability fixes prioritised; risky launches
  need explicit sign-off.
- Budget exhausted: feature freeze except reliability/security work until
  the rolling window recovers.

Write the policy down with product owners in the room. An SLO nobody agreed
to act on is just a graph.
