"""Thin wrapper around the Langfuse SDK so the rest of the codebase never
imports langfuse directly. If keys aren't configured, tracing becomes a
no-op instead of crashing the pipeline — useful for local dev without a
Langfuse account yet.
"""
from __future__ import annotations
from contextlib import contextmanager
from typing import Any, Optional

from config import settings

_client = None
_enabled = bool(settings.langfuse_public_key and settings.langfuse_secret_key)

if _enabled:
    from langfuse import Langfuse

    _client = Langfuse(
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
        host=settings.langfuse_host,
    )


def is_enabled() -> bool:
    return _enabled


def get_client():
    return _client


@contextmanager
def trace_run(name: str, input_data: Optional[dict] = None, metadata: Optional[dict] = None):
    """Top-level trace for one full pipeline run (one user query)."""
    if not _enabled:
        yield _NoopSpan()
        return
    trace = _client.trace(name=name, input=input_data, metadata=metadata or {})
    try:
        yield trace
    finally:
        pass  # Langfuse traces auto-flush; explicit flush happens at process exit


@contextmanager
def span(parent, name: str, input_data: Optional[dict] = None, metadata: Optional[dict] = None):
    """A sub-step within a trace: one agent's turn, one tool call, etc."""
    if not _enabled or parent is None:
        yield _NoopSpan()
        return
    s = parent.span(name=name, input=input_data, metadata=metadata or {})
    try:
        yield s
        s.end(output=None)
    except Exception as e:
        s.end(level="ERROR", status_message=str(e))
        raise


def log_generation(
    parent,
    name: str,
    model: str,
    input_data: Any,
    output_data: Any,
    usage: Optional[dict] = None,
    metadata: Optional[dict] = None,
):
    """Record one LLM call (generation) with token usage for cost tracking."""
    if not _enabled or parent is None:
        return
    parent.generation(
        name=name,
        model=model,
        input=input_data,
        output=output_data,
        usage=usage,
        metadata=metadata or {},
    )


def flush():
    if _enabled and _client is not None:
        _client.flush()


class _NoopSpan:
    """Stand-in used when tracing is disabled, so calling code doesn't need
    `if is_enabled()` checks everywhere."""

    def span(self, *args, **kwargs):
        return _NoopSpan()

    def generation(self, *args, **kwargs):
        pass

    def end(self, *args, **kwargs):
        pass

    def update(self, *args, **kwargs):
        pass
