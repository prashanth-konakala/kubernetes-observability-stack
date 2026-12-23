"""Minimal example: OpenTelemetry traces + metrics in one service.

I have recently started working with OpenTelemetry; this is the pattern I
am adopting for new services. Telemetry goes to the OpenTelemetry
Collector, which exports to Dynatrace, Datadog and Splunk HEC.

Run:  pip install opentelemetry-sdk opentelemetry-exporter-otlp
      OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector.observability.svc:4317 \
      python instrumented_service.py
"""
import os

try:
    from opentelemetry import metrics, trace
    from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
except ImportError:  # keep the example runnable without the SDK installed
    metrics = trace = None


def setup_telemetry(service_name: str = "example-service"):
    """Configure OTLP trace/metric export to the collector, if SDK present."""
    if trace is None:
        print("OpenTelemetry SDK not installed; running without telemetry.")
        return None, None
    resource = Resource.create({"service.name": service_name})
    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(tracer_provider)
    reader = PeriodicExportingMetricReader(OTLPMetricExporter())
    metrics.set_meter_provider(MeterProvider(resource=resource, metric_readers=[reader]))
    tracer = trace.get_tracer(service_name)
    meter = metrics.get_meter(service_name)
    requests = meter.create_counter("http.requests", description="HTTP requests")
    latency = meter.create_histogram("http.request.duration", unit="ms")
    return tracer, (requests, latency)


def handle_request(tracer=None, instruments=None, job: str = "example-service") -> int:
    """Stand-in handler showing where spans/metrics are recorded."""
    status = 200  # real handler logic goes here
    if tracer is not None and instruments is not None:
        requests, latency = instruments
        with tracer.start_as_current_span("handle_request") as span:
            span.set_attribute("http.status_code", status)
            requests.add(1, {"job": job, "code": str(status)})
            latency.record(12.5, {"job": job})
    return status


if __name__ == "__main__":
    endpoint = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    tracer, instruments = setup_telemetry()
    print(f"Example service ready; OTLP endpoint: {endpoint}")
    print("handle_request() ->", handle_request(tracer, instruments))
