import json
import os
import sys
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from opentelemetry import context, trace
from opentelemetry.propagate import extract, inject
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import ReadableSpan, TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    SpanExporter,
    SpanExportResult,
)

FILE = Path(os.environ.get("TRACE_FILE", "data/spans.jsonl"))
# Our four kinds of step. Everybody uses these names, so that one search finds them all.
KINDS = ("model", "tool", "retrieval", "approval")


class ToFile(SpanExporter):
    """One line for each finished step. A company would send them to a trace service in the same way."""
    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        FILE.parent.mkdir(parents=True, exist_ok=True)
        with FILE.open("a") as file:
            for s in spans:
                if s.instrumentation_scope and s.instrumentation_scope.name != "fde-lab":
                    continue  # libraries add hundreds of tiny steps of their own
                assert s.context and s.start_time and s.end_time
                file.write(json.dumps({"trace": f"{s.context.trace_id:032x}", "id": f"{s.context.span_id:016x}",
                                       "parent": f"{s.parent.span_id:016x}" if s.parent else None, "name": s.name,
                                       "service": s.resource.attributes.get("service.name"), "start": s.start_time / 1e9,
                                       "ms": round((s.end_time - s.start_time) / 1e6), "ok": s.status.is_ok or s.status.is_unset,
                                       "about": dict(s.attributes or {})}) + "\n")
        return SpanExportResult.SUCCESS


def start(service: str) -> None:
    provider = TracerProvider(resource=Resource.create({"service.name": service}))
    provider.add_span_processor(SimpleSpanProcessor(ToFile()))
    if os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT"):
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
            OTLPSpanExporter,
        )
        provider.add_span_processor(SimpleSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(provider)


@contextmanager
def step(name: str, kind: str = "", **about: Any) -> Iterator[trace.Span]:
    if kind and kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    with trace.get_tracer("fde-lab").start_as_current_span(f"{kind} {name}".strip()) as span:
        span.set_attributes({k: v for k, v in about.items() if v is not None})
        yield span


def headers() -> dict[str, str]:
    """Put these on every call to another service. They carry the trace with them."""
    carrier: dict[str, str] = {}
    inject(carrier)
    return carrier


@contextmanager
def from_headers(given: dict[str, str]) -> Iterator[None]:
    """The other side of headers(): go on with the caller's trace."""
    token = context.attach(extract(given))
    try:
        yield
    finally:
        context.detach(token)


def tree(which: str = "") -> str:
    """Draw one trace. Without an ID, the newest one."""
    rows = [json.loads(line) for line in FILE.read_text().splitlines()]
    which = which or max(rows, key=lambda r: r["start"])["trace"]
    mine = sorted((r for r in rows if r["trace"] == which), key=lambda r: r["start"])
    known, lines = {r["id"] for r in mine}, [f"trace {which}"]

    def draw(parent: str | None, depth: int) -> None:
        for r in mine:
            if r["parent"] == parent or (parent is None and r["parent"] not in known):
                about = "  ".join(f"{k}={v}" for k, v in r["about"].items())
                lines.append(f"{'  ' * depth}{r['ms']:6} ms  {r['service']}: {r['name']}  {about}{'' if r['ok'] else '  FAILED'}")
                draw(r["id"], depth + 1)
    draw(None, 0)
    leaves = [r for r in mine if r["id"] not in {x["parent"] for x in mine}]
    slow = max(leaves, key=lambda r: r["ms"])
    return "\n".join([*lines, f"slowest step: {slow['service']}: {slow['name']}, {slow['ms']} ms"])


if __name__ == "__main__":
    print(tree(*sys.argv[1:]))
