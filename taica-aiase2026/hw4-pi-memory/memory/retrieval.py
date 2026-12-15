"""Retrieval helpers for the PI memory harness."""
from __future__ import annotations

from collections.abc import Iterable

from .bm25 import bm25_search, tokenize
from .schema import MemoryScope


def build_memory_document(obs: dict) -> str:
    """Text indexed by the deterministic BM25 path."""
    tags = obs.get("tags") or []
    return " ".join([str(obs.get("summary", "")), *[str(tag) for tag in tags]])


def build_entity_text(obs: dict) -> str:
    """Lightweight entity surface used by optional fusion reranking."""
    scope = MemoryScope.from_observation(obs)
    scope_parts = [value for value in scope.as_dict().values()]
    tags = obs.get("tags") or []
    return " ".join([str(obs.get("summary", "")), *[str(tag) for tag in tags], *scope_parts])


def hybrid_search(
    query: str,
    docs: list[dict],
    k: int = 8,
    bm25_weight: float = 0.85,
    entity_weight: float = 0.15,
) -> list[dict]:
    """Fuse BM25 with deterministic entity/tag overlap.

    This is intentionally dependency-free. It gives the harness a mem0-like
    multi-signal search seam while preserving ``bm25_search`` as the standard,
    testable lexical implementation.
    """
    if k <= 0 or not docs:
        return []

    ranked = bm25_search(query, docs, len(docs))
    by_id = {str(doc.get("id", "")): (index, doc) for index, doc in enumerate(docs)}
    max_bm25 = max((row["score"] for row in ranked), default=0.0)
    query_terms = set(tokenize(query))

    fused: list[tuple[int, str, float, dict]] = []
    for row in ranked:
        doc_id = str(row["id"])
        index, doc = by_id[doc_id]
        bm25_score = float(row["score"])
        bm25_norm = bm25_score / max_bm25 if max_bm25 > 0 else 0.0
        entity_score = _overlap_score(query_terms, tokenize(str(doc.get("entities", ""))))
        score = (bm25_weight * bm25_norm) + (entity_weight * entity_score)
        signals = {"bm25": bm25_score, "bm25_norm": bm25_norm, "entity": entity_score}
        fused.append((index, doc_id, score, signals))

    fused.sort(key=lambda item: (-item[2], item[0]))
    return [
        {"id": doc_id, "score": score, "signals": signals}
        for index, doc_id, score, signals in fused[:k]
    ]


def _overlap_score(query_terms: set[str], candidate_terms: Iterable[str]) -> float:
    if not query_terms:
        return 0.0
    candidate_set = set(candidate_terms)
    return len(query_terms & candidate_set) / len(query_terms)
