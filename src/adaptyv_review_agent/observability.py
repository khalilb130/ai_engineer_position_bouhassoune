from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Iterator

from .config import Settings


def setup_observability(settings: Settings) -> None:
    """Configure Agent Framework's OpenTelemetry instrumentation from settings.

    No-ops when ``ENABLE_INSTRUMENTATION`` is false, so running without an
    OTel collector configured never fails.
    """
    if not settings.enable_instrumentation:
        return

    os.environ.setdefault("ENABLE_INSTRUMENTATION", "true")
    os.environ.setdefault("ENABLE_SENSITIVE_DATA", str(settings.enable_sensitive_data).lower())
    os.environ.setdefault("ENABLE_CONSOLE_EXPORTERS", str(settings.enable_console_exporters).lower())

    from agent_framework.observability import configure_otel_providers

    configure_otel_providers()


@contextmanager
def review_span(experiment_id: str) -> Iterator[object]:
    """Wraps the deterministic analysis step in a custom span, if OTel is configured.

    Yields the span (or ``None`` when OTel isn't wired up) so the caller can set
    ``adaptyv.flags_found`` once findings are known.
    """
    try:
        from agent_framework.observability import get_tracer
    except ImportError:
        yield None
        return

    tracer = get_tracer(__name__)
    with tracer.start_as_current_span("analyze_results") as span:
        span.set_attribute("adaptyv.experiment_id", experiment_id)
        yield span
