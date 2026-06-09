"""mem0-inspired memory harness for the PI agent.

The harness keeps the same three-part loop as mem0 integrations:
retrieve context, let the agent generate, then store useful observations. The
current PI bridge reaches this through ``memory.core`` and ``memory.cli``.
"""
from __future__ import annotations

import os
import time
from typing import Any

from .bm25 import bm25_search
from .retrieval import build_entity_text, build_memory_document, hybrid_search
from .schema import (
    DEFAULT_AGENT_ID,
    DEFAULT_APP_ID,
    DEFAULT_LAYER,
    MemoryScope,
    PrivacyFiltered,
    facts_from_messages,
    normalize_observation,
)
from .store import JsonStore


class PiMemoryHarness:
    """Local memory service boundary used by the PI bridge and tests."""

    def __init__(
        self,
        store: JsonStore,
        default_scope: MemoryScope | None = None,
        retrieval_mode: str | None = None,
    ):
        self.store = store
        self.default_scope = default_scope or MemoryScope()
        self.retrieval_mode = (
            retrieval_mode or os.environ.get("PI_MEMORY_RETRIEVAL") or "bm25"
        ).lower()

    @classmethod
    def from_path(
        cls,
        path: str,
        default_scope: MemoryScope | None = None,
        retrieval_mode: str | None = None,
    ) -> "PiMemoryHarness":
        return cls(JsonStore(path), default_scope=default_scope, retrieval_mode=retrieval_mode)

    def add_memory(
        self,
        messages: list[dict[str, Any]],
        user_id: str | None = None,
        agent_id: str | None = DEFAULT_AGENT_ID,
        app_id: str | None = DEFAULT_APP_ID,
        run_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> list[str]:
        """Extract facts from messages and persist them.

        A local LLM extractor can replace ``facts_from_messages`` later without
        changing the PI bridge, storage, or benchmark entry points.
        """
        metadata = metadata or {}
        scope = MemoryScope(
            user_id=user_id or metadata.get("user_id") or metadata.get("userId"),
            agent_id=agent_id or metadata.get("agent_id") or metadata.get("agentId"),
            app_id=app_id or metadata.get("app_id") or metadata.get("appId"),
            run_id=run_id
            or metadata.get("run_id")
            or metadata.get("runId")
            or metadata.get("sessionId"),
            layer=metadata.get("layer") or DEFAULT_LAYER,
        )

        stored_ids: list[str] = []
        for fact in facts_from_messages(messages, metadata=metadata):
            obs = {
                "summary": fact,
                "timestamp": int(time.time() * 1000),
                "toolName": metadata.get("tool_name") or metadata.get("toolName") or "add_memory",
                "tags": metadata.get("tags") or [],
                "scope": scope.as_dict(),
            }
            conflict_key = metadata.get("conflict_key") or metadata.get("conflictKey")
            if conflict_key:
                obs["conflict_key"] = str(conflict_key)

            try:
                normalized = normalize_observation(obs, default_scope=self.default_scope)
            except PrivacyFiltered:
                continue
            if self.store.add(normalized):
                stored_ids.append(normalized["id"])
        return stored_ids

    def capture_observation(self, obs: dict[str, Any]) -> bool:
        """Store one already-extracted observation."""
        try:
            normalized = normalize_observation(obs, default_scope=self.default_scope)
        except PrivacyFiltered:
            return False
        return self.store.add(normalized)

    def search_memory(
        self,
        query: str,
        k: int = 8,
        filters: dict[str, Any] | None = None,
        retrieval_mode: str | None = None,
    ) -> list[dict[str, Any]]:
        """Search memories and return observations plus retrieval signals."""
        if k <= 0:
            return []

        candidates = self._candidate_observations(filters)
        docs = [
            {
                "id": obs["id"],
                "text": build_memory_document(obs),
                "entities": build_entity_text(obs),
            }
            for obs in candidates
        ]
        by_id = {obs["id"]: obs for obs in candidates}

        mode = (retrieval_mode or self.retrieval_mode).lower()
        if mode == "hybrid":
            ranked = hybrid_search(query, docs, k)
        else:
            ranked = [
                {"id": row["id"], "score": row["score"], "signals": {"bm25": row["score"]}}
                for row in bm25_search(query, docs, k)
            ]

        hits: list[dict[str, Any]] = []
        for row in ranked:
            obs = by_id.get(row["id"])
            if obs is None:
                continue
            hits.append({
                "observation": obs,
                "score": float(row.get("score", 0.0)),
                "signals": row.get("signals", {}),
            })
        return hits

    def build_injection(
        self,
        query: str,
        token_budget: int = 2000,
        k: int = 8,
        filters: dict[str, Any] | None = None,
    ) -> str:
        header = "[Memory - from previous sessions]"
        lines: list[str] = []
        used = _estimate_tokens(header)

        for hit in self.search_memory(query, k=k, filters=filters):
            if hit["score"] <= 0:
                continue

            obs = hit["observation"]
            line = f"- {obs['summary']}"
            cost = _estimate_tokens(line)
            if used + cost > token_budget:
                break
            lines.append(line)
            used += cost

        return "\n".join([header, *lines]) if lines else ""

    def _candidate_observations(self, filters: dict[str, Any] | None) -> list[dict[str, Any]]:
        candidates: list[dict[str, Any]] = []
        for raw in self.store.all():
            try:
                obs = normalize_observation(raw, default_scope=self.default_scope)
            except ValueError:
                continue

            if MemoryScope.from_observation(obs, fallback=self.default_scope).matches(filters):
                candidates.append(obs)
        return candidates


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)
