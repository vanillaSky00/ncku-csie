import time
import pickle
from pathlib import Path
from hands.hand_interface import HandProtocol, HandResult, Chunk
from session.exceptions import HandFailure

class BM25Hand:
    """
    Vendor adapter: BM25 sparse retrieval.
    Only file that imports rank_bm25.

    Corpus is persisted to disk (pickle) so the in-memory index survives
    across sessions. index() saves; health_check() / retrieve() auto-load.
    """
    def __init__(self, corpus_path: str = "data/.bm25_corpus"):
        try:
            from rank_bm25 import BM25Okapi
            self._BM25Okapi = BM25Okapi
        except ImportError:
            raise RuntimeError("pip install rank-bm25")
        self._corpus_path = Path(corpus_path)
        self._corpus: list[Chunk] = []
        self._index               = None
        self._load()   # restore from disk if available

    @property
    def name(self) -> str:
        return "bm25_sparse"

    # ── Index ──────────────────────────────────────────────────────────

    def index(self, chunks: list[Chunk]) -> None:
        # Mirror ChromaDB upsert behaviour: replace chunks from the same source,
        # accumulate chunks from other sources — so per-file calls compose correctly.
        if chunks:
            sources = {c.source for c in chunks}
            self._corpus = [c for c in self._corpus if c.source not in sources]
        self._corpus.extend(chunks)
        self._rebuild()
        self._save()

    def _rebuild(self):
        tokenized = [c.text.lower().split() for c in self._corpus]
        self._index = self._BM25Okapi(tokenized)

    # ── Retrieve ───────────────────────────────────────────────────────

    def retrieve(self, query: str, k: int = 5) -> HandResult:
        t0 = time.monotonic()
        if not self._corpus:
            raise HandFailure(self.name, "Index is empty — run data_update.py first", retryable=False)
        try:
            scores  = self._index.get_scores(query.lower().split())
            top_idx = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
            chunks  = [
                Chunk(**{**vars(self._corpus[i]), "score": float(scores[i])})
                for i in top_idx
            ]
            return HandResult(
                chunks    = chunks,
                hand_name = self.name,
                latency_ms = (time.monotonic() - t0) * 1000,
            )
        except Exception as e:
            raise HandFailure(self.name, str(e), retryable=True) from e

    # ── Health ─────────────────────────────────────────────────────────

    def health_check(self) -> bool:
        return self._index is not None and len(self._corpus) > 0

    # ── Persistence ────────────────────────────────────────────────────

    def _save(self) -> None:
        self._corpus_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._corpus_path, "wb") as f:
            pickle.dump(self._corpus, f)

    def _load(self) -> None:
        if not self._corpus_path.exists():
            return
        try:
            with open(self._corpus_path, "rb") as f:
                self._corpus = pickle.load(f)
            self._rebuild()
        except Exception:
            # Corrupt or stale corpus — start fresh
            self._corpus = []
            self._index  = None
