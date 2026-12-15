"""BM25-lite scoring for memory retrieval.

This module assigns a relevance score to each document for a query and returns
the top K matches. It is the deterministic core of the assignment.
"""
from __future__ import annotations
import math
import re
from collections import Counter

_TOKEN_RE = re.compile(r"[a-z0-9]+|[\u4e00-\u9fff]")


def tokenize(text: str) -> list[str]:
    """Lowercase text and extract alphanumeric words plus single CJK chars."""
    return _TOKEN_RE.findall(text.lower())


def bm25_search(
    query: str,
    docs: list[dict],
    k: int = 8,
    k1: float = 1.5,
    b: float = 0.75,
) -> list[dict]:
    """
    Standard BM25 ranking.

    docs = [{"id": str, "text": str}, ...].
    Returns [{"id", "score"}, ...] sorted by descending score, limited to k.

      score(q,d) = Σ_qi IDF(qi) * (tf*(k1+1)) / (tf + k1*(1 - b + b*|d|/avgdl))
      IDF(qi)    = ln( (N - n + 0.5)/(n + 0.5) + 1 )
      tf = count of qi in d | |d| = document length | avgdl = average length
      N = number of documents | n = documents containing qi

    Steps:
      1) Tokenize each document, store document lengths, and compute avgdl.
      2) Compute document frequency (df) for each term.
      3) Sum each query term's BM25 contribution for every document.
      4) Sort by descending score and preserve input order for ties.

    The pnpm example in tests/ is a good manual sanity check before using PI or
    running the benchmark.
    """
    if k <= 0 or not docs:
        return []

    query_terms = tokenize(query)
    tokenized_docs = [tokenize(str(doc.get("text", ""))) for doc in docs]
    doc_lengths = [len(tokens) for tokens in tokenized_docs]
    avgdl = sum(doc_lengths) / len(doc_lengths) if doc_lengths else 0.0

    df: Counter[str] = Counter()
    for tokens in tokenized_docs:
        df.update(set(tokens))

    # BM25 normally treats the query as a set of terms; preserving the first
    # occurrence keeps repeated words from artificially inflating a score.
    query_vocabulary = list(dict.fromkeys(query_terms))
    n_docs = len(docs)
    scores: list[tuple[int, str, float]] = []

    for index, (doc, tokens, doc_len) in enumerate(zip(docs, tokenized_docs, doc_lengths)):
        tf = Counter(tokens)
        score = 0.0

        if query_vocabulary and doc_len > 0 and avgdl > 0:
            for term in query_vocabulary:
                term_frequency = tf.get(term, 0)
                if term_frequency == 0:
                    continue

                doc_frequency = df[term]
                idf = math.log(((n_docs - doc_frequency + 0.5) / (doc_frequency + 0.5)) + 1)
                normalizer = term_frequency + k1 * (1 - b + b * doc_len / avgdl)
                score += idf * (term_frequency * (k1 + 1)) / normalizer

        scores.append((index, str(doc.get("id", "")), score))

    ranked = sorted(scores, key=lambda item: (-item[2], item[0]))
    return [{"id": doc_id, "score": score} for _, doc_id, score in ranked[:k]]
