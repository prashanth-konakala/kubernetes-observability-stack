# Kubernetes Observability Stack

> Metrics, logs, traces and SLOs for Kubernetes with the tools I actually
> use in production: **Dynatrace, Splunk and Datadog** (plus Apica synthetic
> checks), and **OpenTelemetry** — which I have recently started working
> with — as the vendor-neutral instrumentation layer.

By **Prashanth Konakala** — DevOps & Site Reliability Engineer.

## The idea in one picture

```mermaid
flowchart LR
    subgraph Cluster[Kubernetes cluster]
        APP[Applications<br/>OTLP traces/metrics/logs]
        OA[Dynatrace OneAgent<br/>DaemonSet]
        DDA[Datadog Agent<br/>DaemonSet + APM]
        UF[Splunk Universal<br/>Forwarder]
        OTEL[OpenTelemetry<br/>Collector]
    end
    APP --> OA
    APP --> DDA
    APP -->|stdout logs| UF
    APP -->|OTLP| OTEL
    OA --> DT[Dynatrace<br/>APM, infra, RUM, Davis AI]
    OTEL -->|OTLP/HTTP| DT
    OTEL -->|Datadog exporter| DD[Datadog<br/>APM, infra, monitors]
    DDA --> DD
    UF -->|HEC| SPL[Splunk<br/>SPL search, dashboards, alerts]
    OTEL -->|Splunk HEC exporter| SPL
    DT --> ONCALL[On-call]
    DD --> ONCALL
    SPL --> ONCALL
    APICA[Apica synthetic checks] --> ONCALL
```

- **Dynatrace** answers "where is the problem and what caused it?" —
  OneAgent auto-instrumentation, service flow, Davis AI root-cause analysis.
- **Splunk** answers "what exactly happened, across every log?" — SPL
  search, event correlation, saved-search alerting.
- **Datadog** answers "how is the platform behaving right now?" — Agent/APM,
  infrastructure metrics, monitors and dashboards.
- **OpenTelemetry** is the portable plumbing: instrument once with OTLP,
  export to Dynatrace, Datadog or Splunk without re-instrumenting apps.
  I have started working with OTel recently and am adopting it as the
  standard path for new services.
- **SLOs** answer "should a human be woken up?" — burn-rate alerting
  implemented per platform in `monitoring/slo-alerts.yaml`.

## What's inside

| Path | Contents |
|---|---|
| `manifests/namespace.yaml` | `observability` namespace |
| `manifests/dynatrace/` | OneAgent DaemonSet + ActiveGate examples |
| `manifests/datadog/` | Datadog Agent DaemonSet + Cluster Agent examples |
| `manifests/splunk/` | Universal Forwarder DaemonSet + HEC output config |
| `manifests/otel-collector/` | OpenTelemetry Collector: OTLP in, Dynatrace/Datadog/Splunk HEC out |
| `monitoring/slo-alerts.yaml` | SLO burn-rate + saturation alerts as Dynatrace metric events, Datadog monitors and Splunk saved searches |
| `monitoring/splunk-spl-queries.md` | SPL queries for errors, latency, crash loops and burn rate |
| `dashboards/` | Example dashboard definitions: Dynatrace, Datadog, Splunk |
| `docs/slo-guide.md` | How to pick SLOs and error budgets |
| `docs/alerting-runbooks.md` | What to do when each alert fires |
| `docs/architecture.md` | Design choices, data flow, retention, security |
| `examples/` | Minimal OpenTelemetry-instrumented Python service + pod annotations |
| `scripts/validate_manifests.py` | YAML/JSON validation used by CI |

## Quick start (reference, non-production)

```bash
# 1. Create secrets first (never commit real tokens):
kubectl -n observability create secret generic dynatrace-tokens \
  --from-literal=api-token=<DT_API_TOKEN> --from-literal=data-ingest-token=<DT_INGEST_TOKEN>
kubectl -n observability create secret generic datadog-keys \
  --from-literal=api-key=<DD_API_KEY>
kubectl -n observability create secret generic splunk-hec \
  --from-literal=hec-token=<SPLUNK_HEC_TOKEN>
# 2. Replace placeholder tenant/site/HEC endpoints in the manifests, then:
kubectl apply -k manifests/
kubectl -n observability get pods
```

> These are **reference manifests**, deliberately small and readable. In
> production I deploy the vendor operators/Helm charts (Dynatrace Operator,
> Datadog Operator/Helm, Splunk Connect) and keep dashboards, SLOs and
> alert definitions as code — which is what `monitoring/` and `dashboards/`
> here are for. Pin image versions, set resource limits, and never expose
> agent/collector endpoints publicly.

## Alerting philosophy

1. **Page on symptoms** (error-budget burn, user-facing latency), ticket on
   causes (disk filling, cert expiring).
2. **Every alert links a runbook** (`docs/alerting-runbooks.md`).
3. **Multi-window burn-rate alerts** catch fast and slow burns without
   flapping — see `monitoring/slo-alerts.yaml`.
4. If an alert needs no human action, it is a dashboard panel, not an alert.

## License

MIT — see [LICENSE](LICENSE).
