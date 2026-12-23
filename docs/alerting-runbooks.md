# Alerting Runbooks

First response for every alert in `monitoring/slo-alerts.yaml`. Keep each
entry short: what it means, first checks, likely causes, escalation.

## SLOFastBurn
**Means:** users are failing fast enough to burn 2% of the monthly error
budget in an hour. This is a live incident until proven otherwise.
**Check:** Dynatrace problem/service flow (which service, which errors),
Datadog APM error rate by endpoint, Splunk top failing endpoints
(`monitoring/splunk-spl-queries.md`), recent deploys/config changes,
Apica synthetic results.
**Act:** if a deploy correlates, roll back first and debug after. Declare an
incident if user impact is confirmed; assign an incident lead and a comms owner.

## SLOSlowBurn
**Means:** elevated errors over hours — a slow leak, not a fire.
**Check:** Splunk error logs for the service, top failing endpoints,
dependency timeouts, retry storms. Create a ticket with the dashboard
attached; fix within the sprint or the budget policy tightens releases.

## NodeDiskFillingUp
**Check:** `kubectl describe node`, largest log/image directories, PVC usage,
Dynatrace/Datadog host disk trend.
**Usual causes:** unbounded app logs, image cache growth, a volume that needs
expansion. Ship logs to Splunk with retention; never delete blindly on a
node running stateful workloads.

## PodCrashLooping
**Check:** `kubectl -n <ns> logs <pod> --previous`, `describe pod` for
OOMKilled / probe failures / config errors, Splunk `k8s_events` search.
Fix the cause; raising restart tolerance hides it. If it started with a
deploy, roll back.

## DeploymentReplicasUnavailable
**Check:** rollout status, scheduling events (insufficient CPU/memory,
taints), image pull errors, readiness probe failures. If capacity-bound,
scale nodes or trim requests — do not just raise replicas into a full cluster.

## HighPodMemoryVsLimit
**Check:** memory trend vs traffic in Dynatrace/Datadog, heap settings vs
container limit, leaks (monotonic growth at flat traffic). Short term:
raise limit with headroom from node capacity. Long term: profile; a limit
raise is a loan, not a fix.

## Escalation
Page alerts unacknowledged in 10 minutes escalate to secondary on-call;
user-impacting incidents > 30 minutes escalate to the incident manager.
Every page gets a short post-incident note: impact, cause, fix, follow-ups.
