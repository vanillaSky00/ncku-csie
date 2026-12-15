"""
Wraps brain and hand calls with tracing.
Session never calls tracing directly — decorators are applied in registry.py.
"""
import time, functools, os
from brain.brain_interface import BrainResponse
from hands.hand_interface import HandResult
from session.exceptions import BrainFailure, HandFailure

def _langsmith_enabled() -> bool:
    return bool(os.getenv("LANGCHAIN_TRACING_V2") and os.getenv("LANGCHAIN_API_KEY"))

def trace_brain(method):
    """Decorator: wrap a brain.chat() call with tracing + token logging."""
    @functools.wraps(method)
    def wrapper(self, messages, **kwargs) -> BrainResponse:
        t0 = time.monotonic()
        try:
            result: BrainResponse = method(self, messages, **kwargs)
            elapsed = (time.monotonic() - t0) * 1000
            _emit_brain_span(
                model    = result.model_used,
                messages = messages,
                response = result.content,
                latency  = elapsed,
                tokens   = result.input_tokens + result.output_tokens,
                success  = True,
            )
            return result
        except BrainFailure as e:
            _emit_brain_span(
                model    = getattr(self, "model_name", "unknown"),
                messages = messages,
                response = str(e),
                latency  = (time.monotonic() - t0) * 1000,
                tokens   = 0,
                success  = False,
            )
            raise
    return wrapper

def trace_hand(method):
    """Decorator: wrap a hand.retrieve() call with latency + chunk count logging."""
    @functools.wraps(method)
    def wrapper(self, query, **kwargs) -> HandResult:
        t0 = time.monotonic()
        try:
            result: HandResult = method(self, query, **kwargs)
            _emit_hand_span(
                hand     = result.hand_name,
                query    = query,
                n_chunks = len(result.chunks),
                latency  = result.latency_ms,
                success  = True,
            )
            return result
        except HandFailure as e:
            _emit_hand_span(
                hand     = getattr(self, "name", "unknown"),
                query    = query,
                n_chunks = 0,
                latency  = (time.monotonic() - t0) * 1000,
                success  = False,
            )
            raise
    return wrapper

# ── emit helpers ────────────────────────────────────────────────────────

def _emit_brain_span(**kw):
    print(f"[BRAIN] model={kw['model']} latency={kw['latency']:.0f}ms "
          f"tokens={kw['tokens']} ok={kw['success']}")
    if _langsmith_enabled():
        try:
            from langsmith import traceable  # noqa — only loaded if enabled
            # LangSmith auto-captures via LANGCHAIN_TRACING_V2=true env var
        except ImportError:
            pass

def _emit_hand_span(**kw):
    print(f"[HAND]  name={kw['hand']} chunks={kw['n_chunks']} "
          f"latency={kw['latency']:.0f}ms ok={kw['success']}")