"""Public facade for capture, retrieve, and injection operations."""
from __future__ import annotations
import hashlib
import os
import time
from pathlib import Path

from .store import JsonStore
from .harness import PiMemoryHarness
from .schema import DEFAULT_AGENT_ID, DEFAULT_APP_ID

_store_path = os.environ.get("PI_MEMORY_PATH") or str(Path.home() / ".pi-memory.json")
_harness: PiMemoryHarness | None = None


def _get_store() -> JsonStore:
    return _get_harness().store


def _get_harness() -> PiMemoryHarness:
    global _harness
    if _harness is None:
        _harness = PiMemoryHarness.from_path(_store_path)
    return _harness


def set_memory_path(path: str) -> None:
    """Set the memory file path and reload the harness."""
    global _store_path, _harness
    _store_path = path
    _harness = PiMemoryHarness.from_path(_store_path)


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def estimate_tokens(text: str) -> int:
    """Rough token estimate, approximately character count divided by four."""
    return max(1, len(text) // 4)


def make_observation(
    summary: str,
    session_id: str = "s",
    tool_name: str = "remember",
    tags: list[str] | None = None,
    conflict_key: str | None = None,
) -> dict:
    obs = {
        "id": sha256(summary),
        "sessionId": session_id,
        "timestamp": int(time.time() * 1000),
        "toolName": tool_name,
        "summary": summary,
        "tags": tags or [],
        "scope": {
            "agent_id": DEFAULT_AGENT_ID,
            "app_id": DEFAULT_APP_ID,
            "run_id": session_id,
            "layer": "session",
        },
    }
    if conflict_key:
        obs["conflict_key"] = conflict_key
    return obs


def capture(obs: dict) -> bool:
    """Capture and store one observation."""
    return _get_harness().capture_observation(obs)


def retrieve(query: str, k: int, filters: dict | None = None) -> list[dict]:
    """Retrieve the top K observations for a query."""
    return [hit["observation"] for hit in _get_harness().search_memory(query, k=k, filters=filters)]


def build_injection(query: str, token_budget: int = 2000, k: int = 8) -> str:
    """Format retrieved observations within the token budget."""
    return _get_harness().build_injection(query, token_budget=token_budget, k=k)
