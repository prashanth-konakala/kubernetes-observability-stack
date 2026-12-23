# Kubernetes Observability Stack

> Metrics, logs, traces and SLOs for Kubernetes — Prometheus, Grafana, Loki
> and OpenTelemetry, wired together with alert rules that page on user pain,
> not on noise.

By **Prashanth Konakala** — DevOps & Site Reliability Engineer.

## The idea in one picture

```mermaid
flowchart LR
    subgraph Cluster[Kubernetes cluster]
        APP[Applications<br/>/metrics + OTLP traces]
        NE[node-exporter]
        KSM[kube-state-metrics]
        OTEL[OpenTelemetry Collector]
        PROM[Prometheus]
        LOKI[Loki]
        GRAF[Grafana]
        AM[Alertmanager]
    end
    APP -->|scrape| PROM
    NE --> PROM
    KSM --> PROM
    APP -->|OTLP| OTEL
    OTEL -->|metrics / traces| PROM
    APP -->|stdout logs| LOKI
    PROM --> GRAF
    LOKI --> GRAF
    PROM --> AM
    AM -->|page / ticket| ONCALL[On-call]
```

- **Metrics** answer "is it healthy, and how badly?" (Prometheus)
- **Logs** answer "what exactly happened?" (Loki, label-indexed, cheap)
- **Traces** answer "where did the time go?" (OpenTelemetry)
- **SLOs** answer "should a human be woken up?" (burn-rate alerts)

## What's inside

| Path | Contents |
|---|---|
| `manifests/namespace.yaml` | `observability` namespace |
| `manifests/prometheus/` | Prometheus config, deployment, service, RBAC |
| `manifests/grafana/` | Grafana deployment + provisioned datasources |
| `manifests/loki/` | Loki single-binary example deployment |
| `manifests/otel-collector/` | OpenTelemetry Collector (OTLP in, Prometheus out) |
| `manifests/exporters/` | node-exporter DaemonSet, kube-state-metrics |
| `monitoring/alerts.yml` | Recording + alerting rules (SLO burn rate, saturation) |
| `monitoring/prometheus-rule.yaml` | Same rules as a Prometheus Operator `PrometheusRule` |
| `dashboards/` | Grafana dashboard JSON: cluster, service RED, SLO |
| `docs/slo-guide.md` | How to pick SLOs and error budgets |
| `docs/alerting-runbooks.md` | What to do when each alert fires |
| `docs/architecture.md` | Design choices, scaling path, retention |
| `examples/` | Minimal instrumented Python service (metrics + traces) |
| `scripts/validate_manifests.py` | YAML/JSON validation used by CI |

## Quick start (local / non-production)

```bash
kubectl apply -k manifests/
kubectl -n observability get pods
kubectl -n observability port-forward svc/grafana 3000:3000
# Grafana: http://localhost:3000  (change the default admin password immediately)
```

> These are **reference manifests**, deliberately small and readable. For
> production, most teams run the `kube-prometheus-stack` Helm chart (or a
> managed service) and keep their own rules/dashboards — which is exactly
> what `monitoring/` and `dashboards/` here are for. Pin image versions,
> set resource limits, use persistent storage and real ingress/auth before
> any shared use. Never expose Prometheus/Grafana publicly without auth.

## Alerting philosophy

1. **Page on symptoms** (error-budget burn, user-facing latency), ticket on
   causes (disk filling, cert expiring).
2. **Every alert links a runbook** (`docs/alerting-runbooks.md`).
3. **Multi-window burn-rate alerts** catch fast and slow burns without
   flapping — see `monitoring/alerts.yml`.
4. If an alert needs no human action, it is a dashboard panel, not an alert.

## License

MIT — see [LICENSE](LICENSE).
