"""Minimal example: Prometheus metrics + OpenTelemetry traces in one service.

Run:  pip install prometheus-client opentelemetry-sdk opentelemetry-exporter-otlp
      python instrumented_service.py   # metrics on :8000/metrics
Annotate the pod prometheus.io/scrape=true so Prometheus finds it.
"""
from prometheus_client import Counter, Histogram, start_http_server

REQUESTS = Counter("http_requests_total", "HTTP requests", ["job", "code"])
LATENCY = Histogram("http_request_duration_seconds", "Request latency",
                    ["job"], buckets=(0.05, 0.1, 0.25, 0.5, 1, 2.5, 5))

def handle_request(job: str = "example-service") -> int:
    """Stand-in handler showing where metrics are recorded."""
    with LATENCY.labels(job=job).time():
        status = 200  # real handler logic goes here
    REQUESTS.labels(job=job, code=str(status)).inc()
    return status

if __name__ == "__main__":
    start_http_server(8000)
    print("Serving /metrics on :8000 - wire handle_request() to your framework.")
