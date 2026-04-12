import time
from hands.hand_interface import HandProtocol, HandResult, Chunk
from session.exceptions import HandFailure

class BM25Hand:
    """
    Vendor adapter: BM25 sparse retrieval.
    Only file that imports rank_bm25.
    """
    def __init__(self):
        try:
            from rank_bm25 import BM25Okapi
            self._BM25Okapi = BM25Okapi
        except ImportError:
            raise RuntimeError("pip install rank-bm25")
        self._corpus: list[Chunk] = []
        self._index               = None

    @property
    def name(self) -> str:
        return "bm25_sparse"

    def _rebuild(self):
        tokenized = [c.text.lower().split() for c in self._corpus]
        self._index = self._BM25Okapi(tokenized)

    def retrieve(self, query: str, k: int = 5) -> HandResult:
        t0 = time.monotonic()
        if not self._corpus:
            raise HandFailure(self.name, "Index is empty — run index() first", retryable=False)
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

    def index(self, chunks: list[Chunk]) -> None:
        self._corpus = chunks
        self._rebuild()

    def health_check(self) -> bool:
        return self._index is not None