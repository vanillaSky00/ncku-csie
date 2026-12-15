# hands/adapters/reranker_hand.py
import time
from hands.hand_interface import HandProtocol, HandResult, Chunk
from session.exceptions import HandFailure

class RerankerHand:
    """
    Wraps a cross-encoder reranker.
    Takes an existing HandResult and re-scores it.
    Not a primary retriever — used as a post-processing step.
    """
    def __init__(self, model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        try:
            from sentence_transformers import CrossEncoder
            self._model = CrossEncoder(model)
        except ImportError:
            raise RuntimeError("pip install sentence-transformers")
        self._model_name = model

    @property
    def name(self) -> str:
        return "cross_encoder_reranker"

    def rerank(self, query: str, result: HandResult, k: int = 5) -> HandResult:
        t0 = time.monotonic()
        try:
            pairs  = [(query, c.text) for c in result.chunks]
            scores = self._model.predict(pairs).tolist()
            ranked = sorted(
                zip(result.chunks, scores),
                key=lambda x: x[1],
                reverse=True,
            )
            reranked = [
                Chunk(**{**vars(c), "score": float(s)})
                for c, s in ranked[:k]
            ]
            return HandResult(
                chunks    = reranked,
                hand_name = f"{result.hand_name}+{self.name}",
                latency_ms = result.latency_ms + (time.monotonic() - t0) * 1000,
            )
        except Exception as e:
            raise HandFailure(self.name, str(e), retryable=True) from e

    # Required by HandProtocol — reranker is not a primary retriever
    def retrieve(self, query: str, k: int = 5) -> HandResult:
        raise HandFailure(self.name, "RerankerHand is not a primary retriever", retryable=False)

    def index(self, chunks: list[Chunk]) -> None:
        pass  # Reranker has no index

    def health_check(self) -> bool:
        return True