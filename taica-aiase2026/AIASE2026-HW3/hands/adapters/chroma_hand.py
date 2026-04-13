import time
import logging
from hands.hand_interface import HandProtocol, HandResult, Chunk
from session.exceptions import HandFailure

# ChromaDB's telemetry capture() has a broken signature in some versions —
# silence the resulting error noise rather than polluting every run.
logging.getLogger("chromadb.telemetry.product.posthog").setLevel(logging.CRITICAL)

class ChromaHand:
    """
    Vendor adapter: ChromaDB dense retrieval.
    Only file that imports chromadb and sentence_transformers.
    """
    def __init__(self, persist_dir: str, embed_model: str, collection: str = "knowledge"):
        try:
            import chromadb
            from sentence_transformers import SentenceTransformer
        except ImportError:
            raise RuntimeError("pip install chromadb sentence-transformers")

        self._client     = chromadb.PersistentClient(
            path=persist_dir,
            settings=chromadb.Settings(anonymized_telemetry=False),
        )
        self._embedder   = SentenceTransformer(embed_model)
        self._col_name   = collection
        self._collection = None  # lazy load

    @property
    def name(self) -> str:
        return "chroma_dense"

    def _get_col(self):
        if self._collection is None:
            # cosine distance: dist ∈ [0, 1] for normalized embeddings,
            # so score = 1 - dist is always a proper 0–1 relevance value.
            self._collection = self._client.get_or_create_collection(
                self._col_name,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def clear(self) -> None:
        """Drop and recreate the collection (used by pipeline on --rebuild)."""
        try:
            self._client.delete_collection(self._col_name)
        except Exception:
            pass
        self._collection = None   # force re-create on next _get_col()

    def retrieve(self, query: str, k: int = 5) -> HandResult:
        t0 = time.monotonic()
        try:
            vec = self._embedder.encode(query).tolist()
            res = self._get_col().query(query_embeddings=[vec], n_results=k)
            chunks = [
                Chunk(
                    text   = doc,
                    source = meta.get("source", ""),
                    page   = int(meta.get("page", 0)),
                    score  = float(1 - dist),
                    ctype  = meta.get("type", "text"),
                    meta   = meta,
                )
                for doc, meta, dist in zip(
                    res["documents"][0],
                    res["metadatas"][0],
                    res["distances"][0],
                )
            ]
            return HandResult(
                chunks    = chunks,
                hand_name = self.name,
                latency_ms = (time.monotonic() - t0) * 1000,
            )
        except Exception as e:
            raise HandFailure(self.name, str(e), retryable=True) from e

    @staticmethod
    def _safe_meta(meta: dict) -> dict:
        """ChromaDB only accepts str/int/float/bool metadata values."""
        out = {}
        for k, v in meta.items():
            if isinstance(v, (str, int, float, bool)):
                out[k] = v
            elif isinstance(v, list):
                out[k] = ", ".join(str(x) for x in v)
            else:
                out[k] = str(v)
        return out

    def index(self, chunks: list[Chunk]) -> None:
        try:
            col    = self._get_col()
            texts  = [c.text for c in chunks]
            vecs   = self._embedder.encode(texts, show_progress_bar=True).tolist()
            ids    = [f"{c.source}_p{c.page}_{i}" for i, c in enumerate(chunks)]
            metas  = [self._safe_meta({"source": c.source, "page": c.page,
                       "type": c.ctype, **c.meta}) for c in chunks]
            col.upsert(documents=texts, embeddings=vecs, ids=ids, metadatas=metas)
        except Exception as e:
            raise HandFailure(self.name, str(e), retryable=False) from e

    def health_check(self) -> bool:
        try:
            self._get_col().peek(limit=1)
            return True
        except Exception:
            return False