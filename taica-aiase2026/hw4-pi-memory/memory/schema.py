"""Shared memory schema helpers.

The PI bridge sends a compact observation today, while the mem0-inspired
harness benefits from explicit scope fields. This module keeps the translation
in one place so store/retrieval/core stay small.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re
import time
from typing import Any

MEMORY_LAYERS = ("conversation", "session", "user", "organization")
DEFAULT_AGENT_ID = "pi"
DEFAULT_APP_ID = "pi-memory"
DEFAULT_LAYER = "session"

_SECRET_PATTERNS = (
    (re.compile(r"\bsk-[A-Za-z0-9_-]{8,}\b"), "sk-[REDACTED]"),
    (re.compile(r"\bghp_[A-Za-z0-9_]{8,}\b"), "ghp_[REDACTED]"),
    (re.compile(r"\bpassword\s*=\s*[^\s]+", re.IGNORECASE), "password=[REDACTED]"),
)

_REMEMBER_ZH = "\u8a18\u4f4f"
_PLEASE_REMEMBER_ZH = "\u8acb\u8a18\u4f4f"
_FULLWIDTH_COLON = "\uff1a"
_MEMORY_CUE_RE = re.compile(
    rf"^\s*(?:remember(?:\s+that)?|note(?:\s+that)?|{_REMEMBER_ZH}|"
    rf"{_PLEASE_REMEMBER_ZH}|remember:|note:)\s*[:{_FULLWIDTH_COLON}-]?\s*",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class MemoryScope:
    """Entity scope, matching mem0's user/agent/app/run dimensions."""

    user_id: str | None = None
    agent_id: str | None = DEFAULT_AGENT_ID
    app_id: str | None = DEFAULT_APP_ID
    run_id: str | None = None
    layer: str = DEFAULT_LAYER

    @classmethod
    def from_mapping(
        cls,
        data: dict[str, Any] | None,
        fallback: "MemoryScope | None" = None,
    ) -> "MemoryScope":
        data = data or {}
        fallback = fallback or cls()
        layer = _as_optional_str(data.get("layer")) or fallback.layer
        if layer not in MEMORY_LAYERS:
            layer = DEFAULT_LAYER

        return cls(
            user_id=_as_optional_str(data.get("user_id") or data.get("userId")) or fallback.user_id,
            agent_id=_as_optional_str(data.get("agent_id") or data.get("agentId")) or fallback.agent_id,
            app_id=_as_optional_str(data.get("app_id") or data.get("appId")) or fallback.app_id,
            run_id=_as_optional_str(data.get("run_id") or data.get("runId") or data.get("sessionId"))
            or fallback.run_id,
            layer=layer,
        )

    @classmethod
    def from_observation(
        cls,
        obs: dict[str, Any],
        fallback: "MemoryScope | None" = None,
    ) -> "MemoryScope":
        merged: dict[str, Any] = {}
        if isinstance(obs.get("scope"), dict):
            merged.update(obs["scope"])

        scope_keys = (
            "user_id", "userId", "agent_id", "agentId", "app_id", "appId",
            "run_id", "runId", "sessionId", "layer",
        )
        for key in scope_keys:
            if key in obs and obs[key] is not None:
                merged[key] = obs[key]

        return cls.from_mapping(merged, fallback=fallback)

    def as_dict(self) -> dict[str, str]:
        return {k: v for k, v in {
            "user_id": self.user_id,
            "agent_id": self.agent_id,
            "app_id": self.app_id,
            "run_id": self.run_id,
            "layer": self.layer,
        }.items() if v is not None}

    def matches(self, filters: dict[str, Any] | None) -> bool:
        if not filters:
            return True

        current = self.as_dict()
        for key, expected in filters.items():
            normalized_key = _scope_key(key)
            if expected in (None, ""):
                continue

            actual = current.get(normalized_key)
            if isinstance(expected, (list, tuple, set)):
                if actual not in {str(item) for item in expected}:
                    return False
            elif actual != str(expected):
                return False

        return True


def summary_id(summary: str) -> str:
    return hashlib.sha256(summary.encode("utf-8")).hexdigest()


def redact_sensitive(text: str) -> str:
    redacted = text
    for pattern, replacement in _SECRET_PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    return redacted


def normalize_observation(
    obs: dict[str, Any],
    default_scope: MemoryScope | None = None,
) -> dict[str, Any]:
    item = dict(obs)
    summary = redact_sensitive(str(item.get("summary", "")).strip())
    if not summary:
        raise ValueError("memory observation summary cannot be empty")

    item["summary"] = summary
    item.setdefault("id", summary_id(summary))
    item.setdefault("timestamp", int(time.time() * 1000))

    tags = item.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]
    item["tags"] = [str(tag).strip() for tag in tags if str(tag).strip()]

    scope = MemoryScope.from_observation(item, fallback=default_scope)
    item["scope"] = scope.as_dict()
    item["layer"] = scope.layer
    if scope.run_id and not item.get("sessionId"):
        item["sessionId"] = scope.run_id

    return item


def facts_from_messages(
    messages: list[dict[str, Any]],
    metadata: dict[str, Any] | None = None,
) -> list[str]:
    """Deterministic fact extraction used when no local LLM extractor is wired.

    mem0 normally uses an LLM for extraction. For this assignment we keep that
    probabilistic center replaceable and use explicit "remember" cues, falling
    back to a compact transcript observation when asked to store a whole turn.
    """
    metadata = metadata or {}
    explicit_summary = metadata.get("summary")
    if explicit_summary:
        return [redact_sensitive(str(explicit_summary).strip())]

    cued: list[str] = []
    transcript: list[str] = []
    for message in messages:
        role = str(message.get("role", "user")).strip() or "user"
        content = redact_sensitive(str(message.get("content", "")).strip())
        if not content:
            continue

        cleaned = _MEMORY_CUE_RE.sub("", content).strip()
        if cleaned != content:
            cued.append(cleaned)
        transcript.append(f"{role}: {content}")

    if cued:
        return cued
    if metadata.get("store_turn") and transcript:
        return [" | ".join(transcript)]
    return []


def _scope_key(key: str) -> str:
    aliases = {
        "userId": "user_id",
        "agentId": "agent_id",
        "appId": "app_id",
        "runId": "run_id",
        "sessionId": "run_id",
    }
    return aliases.get(key, key)


def _as_optional_str(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None
