# Architecture & Design Choices

## Why these components

| Need | Choice | Why |
|---|---|---|
| Metrics | Prometheus | Pull model fits Kubernetes service discovery; PromQL + recording rules |
| Visualisation | Grafana | One UI across metrics (Prometheus) and logs (Loki) |
| Logs | Loki | Label-indexed like Prometheus; far cheaper than full-text indexing |
| Telemetry plumbing | OpenTelemetry Collector | Vendor-neutral OTLP in; swap backends without re-instrumenting apps |
| Node / object state | node-exporter, kube-state-metrics | The two standard exporters; saturation + desired-vs-actual state |

## Cardinality discipline (the thing that kills Prometheus)

- Labels are for bounded dimensions (job, namespace, status class) — never
  user IDs, request IDs, full URLs or error messages.
- Watch `prometheus_tsdb_head_series`; alert on growth, not just totals.
- Recording rules pre-compute expensive queries (`monitoring/alerts.yml`).

## Retention & storage

Example defaults: Prometheus 15 days local, Loki 7 days. Production pattern:
remote-write metrics to long-term storage (e.g. Thanos/Mimir/managed service)
and logs to object storage, with downsampling for trend/SLO reporting.
Size disks from ingest rate x retention, then add headroom — observability
that fills its own disk during an incident is a special kind of irony.

## Scaling path

1. Single Prometheus + Loki (this repo) — small clusters, evaluation.
2. `kube-prometheus-stack` Helm chart + Prometheus Operator CRDs
   (`monitoring/prometheus-rule.yaml` shows the rule format), PVCs, HA Grafana.
3. Sharded/federated Prometheus or remote-write to a managed backend;
   Loki in distributed mode on object storage; collector as DaemonSet +
   gateway deployment with tail-based trace sampling.

## Security

- Authenticate Grafana (SSO), least-privilege RBAC for exporters/collector.
- No public ingress for Prometheus/Loki APIs; network policies between tiers.
- Scrub secrets/PII from logs and trace attributes at the collector.
- Pin images and scan them like any other workload.
