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

_SECRET_PATTERNS: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (
        re.compile(
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
            re.IGNORECASE | re.DOTALL,
        ),
        "[PRIVATE_KEY_REDACTED]",
        "private_key",
    ),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{8,}\b"), "sk-[REDACTED]", "openai_key"),
    (re.compile(r"\bghp_[A-Za-z0-9_]{8,}\b"), "ghp_[REDACTED]", "github_token"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{8,}\b"), "github_pat_[REDACTED]", "github_token"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{8,}\b"), "xox[REDACTED]", "slack_token"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AKIA[REDACTED]", "aws_access_key"),
    (
        re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{16,}\b", re.IGNORECASE),
        "Bearer [REDACTED]",
        "bearer_token",
    ),
    (
        re.compile(
            r"\b(?P<name>api[_-]?key|token|secret|password)\s*[:=]\s*"
            r"(?P<quote>[\"']?)[^\s,\"']+(?P=quote)",
            re.IGNORECASE,
        ),
        r"\g<name>=[REDACTED]",
        "credential_assignment",
    ),
    (re.compile(r"\b(?:\d[ -]*?){13,19}\b"), "[CARD_REDACTED]", "payment_card"),
)

_REDACTED_VALUE_RE = re.compile(
    r"sk-\[REDACTED\]|ghp_\[REDACTED\]|github_pat_\[REDACTED\]|xox\[REDACTED\]|"
    r"AKIA\[REDACTED\]|Bearer\s+\[REDACTED\]|\[REDACTED\]|"
    r"\[PRIVATE_KEY_REDACTED\]|\[CARD_REDACTED\]",
    re.IGNORECASE,
)
_SENSITIVE_NOISE_RE = re.compile(
    r"\b(?:remember|note|please|my|the|a|an|is|are|was|were|to|for|use|using|"
    r"key|api|secret|token|password|credential|credentials|creds|openai|github|"
    r"aws|slack|bearer)\b",
    re.IGNORECASE,
)
_CONFLICT_TAG_PREFIXES = ("conflict:", "conflict=", "slot:", "slot=")


class PrivacyFiltered(ValueError):
    """Raised when an observation is mostly sensitive material and should drop."""


@dataclass(frozen=True)
class PrivacyDecision:
    text: str
    redacted: bool
    blocked: bool
    reasons: tuple[str, ...] = ()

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


def filter_sensitive_text(text: str) -> PrivacyDecision:
    """Redact known secrets and decide whether a memory should be skipped."""
    redacted = text
    reasons: list[str] = []
    for pattern, replacement, reason in _SECRET_PATTERNS:
        redacted, count = pattern.subn(replacement, redacted)
        if count:
            reasons.append(reason)

    unique_reasons = tuple(dict.fromkeys(reasons))
    blocked = bool(unique_reasons) and _is_secret_only(redacted)
    return PrivacyDecision(
        text=redacted,
        redacted=bool(unique_reasons),
        blocked=blocked,
        reasons=unique_reasons,
    )


def redact_sensitive(text: str) -> str:
    return filter_sensitive_text(text).text


def normalize_conflict_key(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip().lower()
    if not text:
        return None
    if ":" in text:
        namespace, slot = text.split(":", 1)
        namespace = re.sub(r"[^a-z0-9]+", "-", namespace).strip("-")
        slot = re.sub(r"[^a-z0-9]+", "-", slot).strip("-")
        if namespace and slot:
            return f"{namespace}:{slot}"
    normalized = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return normalized or None


def derive_conflict_key(summary: str, tags: list[str]) -> str | None:
    """Derive a deterministic update slot from explicit conflict tags.

    Plain category tags like "backend" or "security" are intentionally ignored:
    those group memories for search, but they are too broad to mean "replace the
    older fact." A tag such as "conflict:package-manager" names a single slot.
    """
    for tag in tags:
        lowered = str(tag).strip().lower()
        for prefix in _CONFLICT_TAG_PREFIXES:
            if lowered.startswith(prefix):
                slot = normalize_conflict_key(lowered[len(prefix):])
                if slot:
                    return f"tag:{slot}"
    return None


def normalize_observation(
    obs: dict[str, Any],
    default_scope: MemoryScope | None = None,
) -> dict[str, Any]:
    item = dict(obs)
    privacy = filter_sensitive_text(str(item.get("summary", "")).strip())
    if privacy.blocked:
        raise PrivacyFiltered("memory observation contains only sensitive values")

    summary = privacy.text.strip()
    if not summary:
        raise ValueError("memory observation summary cannot be empty")

    item["summary"] = summary
    if privacy.redacted:
        item["id"] = summary_id(summary)
    else:
        item.setdefault("id", summary_id(summary))
    item.setdefault("timestamp", int(time.time() * 1000))

    tags = item.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]
    item["tags"] = [str(tag).strip() for tag in tags if str(tag).strip()]

    conflict_key = item.get("conflict_key") or item.get("conflictKey")
    normalized_conflict_key = normalize_conflict_key(conflict_key)
    if normalized_conflict_key:
        item["conflict_key"] = normalized_conflict_key
    else:
        derived_key = derive_conflict_key(summary, item["tags"])
        if derived_key:
            item["conflict_key"] = derived_key

    scope = MemoryScope.from_observation(item, fallback=default_scope)
    item["scope"] = scope.as_dict()
    item["layer"] = scope.layer
    if scope.run_id and not item.get("sessionId"):
        item["sessionId"] = scope.run_id

    if privacy.redacted or isinstance(item.get("privacy"), dict):
        existing_privacy = item.get("privacy") if isinstance(item.get("privacy"), dict) else {}
        old_reasons = existing_privacy.get("reasons", [])
        if isinstance(old_reasons, str):
            old_reasons = [old_reasons]
        reasons = sorted({str(reason) for reason in [*old_reasons, *privacy.reasons] if reason})
        item["privacy"] = {
            **existing_privacy,
            "redacted": bool(existing_privacy.get("redacted")) or privacy.redacted,
            "blocked": False,
            "reasons": reasons,
        }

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
        return [str(explicit_summary).strip()]

    cued: list[str] = []
    transcript: list[str] = []
    for message in messages:
        role = str(message.get("role", "user")).strip() or "user"
        content = str(message.get("content", "")).strip()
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


def _is_secret_only(text: str) -> bool:
    reduced = _REDACTED_VALUE_RE.sub(" ", text)
    reduced = _SENSITIVE_NOISE_RE.sub(" ", reduced)
    reduced = re.sub(r"[^A-Za-z0-9\u4e00-\u9fff]+", " ", reduced).strip()
    return len(reduced) < 4
