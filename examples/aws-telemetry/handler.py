"""Local console exporter: no collector or AWS calls."""
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

provider = TracerProvider(resource=Resource.create())
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
tracer = provider.get_tracer("omd.example")


def handler(event, context):
    with tracer.start_as_current_span("inventory.check") as span:
        span.add_event("inventory.checked", {"items.checked": len(event["items"])})
    return {"ok": True}


if __name__ == "__main__":
    handler({"items": ["example"]}, None)
