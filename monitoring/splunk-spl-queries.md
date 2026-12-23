# Splunk SPL Queries

Saved-search building blocks for the alerts in `slo-alerts.yaml`. Adapt
index, sourcetype and field names to your ingestion (Universal Forwarder
or OpenTelemetry Collector Splunk HEC exporter).

## Error ratio by service (last hour)

```spl
index=k8s_logs sourcetype=kube:container earliest=-1h
| stats count as total, sum(eval(status>=500)) as errors by service
| eval error_ratio=round(errors/total, 4)
| sort - error_ratio
```

## Top failing endpoints

```spl
index=k8s_logs sourcetype=kube:container status>=500 earliest=-6h
| top limit=20 service, path, status
```

## Latency percentiles by service

```spl
index=k8s_logs sourcetype=kube:container earliest=-1h
| stats perc50(duration_ms) as p50, perc95(duration_ms) as p95,
        perc99(duration_ms) as p99 by service
| sort - p95
```

## Crash-looping pods

```spl
index=k8s_events reason IN (BackOff, CrashLoopBackOff) earliest=-15m
| stats count by namespace, pod
| where count > 3
```

## Error-budget burn rate (30-day, 99.9% SLO)

```spl
index=k8s_logs sourcetype=kube:container earliest=-1h
| stats count as total, sum(eval(status>=500)) as errors
| eval burn_rate=round((errors/total)/0.001, 2)
```

## Correlate a deploy with errors

```spl
index=k8s_logs earliest=-2h
| timechart span=5m count(eval(status>=500)) as errors by service
```
