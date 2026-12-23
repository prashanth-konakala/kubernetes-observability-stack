# Architecture & Design Choices

## Why these components

These are the platforms I use in production — not a survey of everything
available.

| Need | Choice | Why |
|---|---|---|
| APM + root cause | Dynatrace (OneAgent, ActiveGate, Davis AI) | Auto-instrumentation, service flow, predictive problem detection |
| Logs + correlation | Splunk (Universal Forwarder, HEC, SPL) | Full-fidelity log search, event correlation, saved-search alerts |
| Infra + APM + monitors | Datadog (Agent, Cluster Agent, APM) | Fast dashboards/monitors, Kubernetes visibility, SLO tracking |
| Synthetic checks | Apica | Outside-in user-journey checks that catch what internal telemetry misses |
| Portable instrumentation | OpenTelemetry Collector | Vendor-neutral OTLP in; export to Dynatrace/Datadog/Splunk without re-instrumenting apps |

I have recently started working with OpenTelemetry and am adopting it as
the standard instrumentation path for new services; existing services keep
their Dynatrace/Datadog agents while OTel coverage grows.

## Data flow

- OneAgent and the Datadog Agent run as DaemonSets for host, container and
  auto-instrumented service telemetry.
- Container logs are forwarded to Splunk via the Universal Forwarder/HEC
  (Splunk Connect for Kubernetes in production).
- New services emit OTLP to the OpenTelemetry Collector, which fans out:
  traces/metrics to Dynatrace and Datadog, logs to Splunk HEC and Datadog.
- SLO burn-rate alerts are defined once in `monitoring/slo-alerts.yaml`
  and implemented as Dynatrace metric events, Datadog monitors and Splunk
  saved searches, so the paging logic does not depend on one vendor.

## Cardinality and cost discipline

- Tags/labels are for bounded dimensions (service, namespace, env, status
  class) — never user IDs, request IDs, full URLs or error messages.
- Watch ingest volume per platform (Dynatrace DDUs, Datadog custom metrics,
  Splunk daily license) and alert on growth, not just totals.
- Sample traces head-based by default; keep errors and slow requests.

## Retention

Retention is a platform setting, not a disk you size: set Dynatrace data
retention, Datadog metric/log retention and Splunk index frozen-time per
data class, with longer retention for SLO/audit data than debug logs.

## Scaling path

1. Vendor agents + collector (this repo) — small/medium clusters.
2. Dynatrace Operator, Datadog Operator/Helm, Splunk Connect; collector as
   DaemonSet + gateway deployment with tail-based trace sampling.
3. Multi-cluster: ActiveGate routing per network zone, Datadog cluster
   checks per cluster, Splunk indexers per region with summary indexing
   for global SLO reporting.

## Security

- Tokens only in Kubernetes Secrets; least-privilege API tokens per platform.
- No public ingress for agent/collector endpoints; network policies between tiers.
- Scrub secrets/PII from logs and trace attributes at the collector.
- Pin images and scan them like any other workload.
