# Kubernetes Observability Stack

**In plain English:** Kubernetes runs many small application pieces (containers) across many machines, constantly moving them around. This case study is about being able to see what all those pieces are doing, so problems are found in minutes, not hours.

> Status: learning/portfolio case study in progress. It explains an approach from my public profile; it is not production code and contains no internal employer details. It complements the AIOps case study, which focuses on Splunk/Dynatrace analysis; this one focuses on the Kubernetes platform itself.

## Why it matters

Containers are short-lived: they start, stop and move between machines all day. Traditional monitoring that watches individual servers misses the picture. Without Kubernetes-aware observability, teams cannot answer simple questions like "which service is slow, and why?"

## The problem

- Pods (the smallest running units) restart and move, so logs disappear with them
- Resource limits set blindly cause throttling or waste
- Alerts fire on infrastructure noise instead of user impact

## The approach

1. **Collect the three signals** — metrics (numbers over time), logs (event records) and traces (the journey of each request) from every pod and node.
2. **Dashboards by service, not server** — health shown per application, with cluster capacity underneath.
3. **Alerts tied to SLOs** — page humans when users are affected, not when a single pod restarts.
4. **Resource visibility** — compare what each service requests, its limit, and what it actually uses, to fix throttling and waste.

## Tools, explained simply

- **Kubernetes / Amazon EKS** — the system that schedules and runs containers; EKS is Amazon's managed version
- **Dynatrace** — automatically maps services and traces requests across pods
- **Splunk** — central search over logs from every pod, kept after pods are gone
- **SLOs/SLIs** — agreed health targets and their measurements, used to set meaningful alerts

## How it flows

```text
Pods & nodes (EKS) -> metrics/logs/traces -> Dynatrace + Splunk
-> service dashboards -> SLO-based alerts -> team investigates with full context
```

## Results (from my public profile)

- Kubernetes observability as part of a platform running at **99.99% uptime**
- Faster diagnosis contributing to **30% faster incident recovery (MTTR)**

## Roadmap

- [x] Case-study write-up
- [ ] Example dashboard panels for a service and a cluster
- [ ] Sample SLO alert rules
- [ ] Resource right-sizing guide for pods

## Author

Prashanth Konakala — DevOps & Site Reliability Engineer

- GitHub: https://github.com/prashanth-konakala
- LinkedIn: https://www.linkedin.com/in/prashanth-konakala-15929962
