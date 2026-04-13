"""
Reads Settings → builds adapters → applies tracing decorators.

Rules:
  - Only file (besides adapters themselves) allowed to import adapters
  - Never instantiates Settings directly — always receives or fetches via get_settings()
  - Never reads os.environ directly — all config comes through Settings fields
  - Tracing is applied here, not inside adapters
"""
from __future__ import annotations

from core.config import Settings, get_settings
from brain.brain_interface import BrainProtocol
from hands.hand_interface import HandProtocol
from observability.tracer import trace_brain, trace_hand


# ─────────────────────────────────────────────
# Brain
# ─────────────────────────────────────────────

def build_brain(s: Settings | None = None) -> BrainProtocol:
    """
    Build the primary brain adapter from settings.
    Pass s explicitly in tests; omit in production (uses singleton).
    """
    s  = s or get_settings()
    bs = s.brain

    brain = _instantiate_brain(
        provider = bs.provider,
        model    = bs.model,
        api_key  = bs.api_key.get_secret_value(),
        api_base = bs.api_base,
    )

    # Apply tracing non-invasively — adapter stays clean
    brain.chat = trace_brain(brain.chat.__func__).__get__(brain, type(brain))
    return brain


def build_fallback_brain(s: Settings | None = None) -> BrainProtocol | None:
    """
    Build the fallback brain. Returns None if BRAIN_FALLBACK_MODEL is unset.
    Session automatically uses this when primary brain raises BrainFailure.
    """
    s  = s or get_settings()
    bs = s.brain

    if not bs.fallback_model:
        return None

    # Fallback always goes through litellm (same proxy, different model)
    brain = _instantiate_brain(
        provider = "litellm",
        model    = bs.fallback_model,
        api_key  = bs.fallback_api_key.get_secret_value() or bs.api_key.get_secret_value(),
        api_base = bs.fallback_api_base or bs.api_base,
    )
    brain.chat = trace_brain(brain.chat.__func__).__get__(brain, type(brain))
    return brain


def _instantiate_brain(
    provider: str,
    model:    str,
    api_key:  str,
    api_base: str,
) -> BrainProtocol:
    """
    Private factory. Import is deferred so unused adapters are never loaded.
    To add a new provider: add an elif here + write brain/adapters/<name>_brain.py.
    """
    if provider == "litellm":
        from brain.adapters.litellm_brain import LiteLLMBrain
        return LiteLLMBrain(model=model, api_base=api_base, api_key=api_key)

    if provider == "openai":
        from brain.adapters.openai_brain import OpenAIBrain
        return OpenAIBrain(model=model, api_key=api_key)

    if provider == "anthropic":
        from brain.adapters.anthropic_brain import AnthropicBrain
        return AnthropicBrain(model=model, api_key=api_key)

    raise ValueError(
        f"Unknown BRAIN_PROVIDER: {provider!r}. "
        f"Add it to _instantiate_brain() and brain/adapters/."
    )


# ─────────────────────────────────────────────
# Hands
# ─────────────────────────────────────────────

def build_hands(s: Settings | None = None) -> list[HandProtocol]:
    """
    Build all hand adapters in the order defined by HANDS_ORDER.
    Session tries them left-to-right on HandFailure — order matters.

    To swap hands for production:
        HANDS_ORDER=pgvector,bm25   ← change .env / docker env, zero code change
    """
    s  = s or get_settings()
    hs = s.hands

    hands: list[HandProtocol] = []

    for name in hs.order:
        hand = _instantiate_hand(name, hs)
        # Apply tracing non-invasively
        hand.retrieve = trace_hand(hand.retrieve.__func__).__get__(hand, type(hand))
        hands.append(hand)

    # Reranker appended last — session decides when to invoke it
    if hs.reranker_enabled:
        from hands.adapters.reranker_hand import RerankerHand
        hands.append(RerankerHand(model=hs.reranker_model))

    return hands


def _instantiate_hand(name: str, hs) -> HandProtocol:
    """
    Private factory. Deferred imports keep startup fast.
    To add a new hand: add an elif here + write hands/adapters/<name>_hand.py.
    """
    if name == "chroma":
        from hands.adapters.chroma_hand import ChromaHand
        return ChromaHand(
            persist_dir = hs.chroma_persist_dir,
            embed_model = hs.embed_model,
            collection  = hs.chroma_collection,
        )

    if name == "bm25":
        from hands.adapters.bm25_hand import BM25Hand
        return BM25Hand()

    if name == "pgvector":
        from hands.adapters.pgvector_hand import PgVectorHand
        return PgVectorHand(dsn=hs.pgvector_dsn.get_secret_value())

    raise ValueError(
        f"Unknown hand: {name!r}. "
        f"Add it to _instantiate_hand() and HANDS_ORDER in .env."
    )
    
def build_sources(s: Settings | None = None) -> list:
    s  = s or get_settings()
    ig = s.ingestion
    sources = []

    for name in ig.sources:
        if name == "arxiv":
            from ingestion.adapters.arxiv_source import ArxivSource
            sources.append(ArxivSource())
        elif name == "pdf":
            from ingestion.adapters.pdf_source import PDFSource
            sources.append(PDFSource(use_hi_res=ig.pdf_hi_res))
        elif name == "markdown":
            from ingestion.adapters.markdown_source import MarkdownSource
            sources.append(MarkdownSource())
        elif name == "web":
            from ingestion.adapters.web_source import WebSource
            sources.append(WebSource(timeout=ig.web_timeout))
        else:
            raise ValueError(f"Unknown source: {name!r}. Add it to build_sources().")

    return sources

def build_pipeline(s: Settings | None = None):
    from ingestion.adapters.pipeline import IngestionPipeline
    s       = s or get_settings()
    ig      = s.ingestion
    hands   = build_hands(s)
    # Pipeline indexes into all non-reranker hands (e.g. both chroma and bm25)
    index_hands = [h for h in hands if h.name != "cross_encoder_reranker"]
    return IngestionPipeline(
        sources        = build_sources(s),
        hand           = index_hands,
        chunk_strategy = ig.chunk_strategy,
        chunk_size     = ig.chunk_size,
        chunk_overlap  = ig.chunk_overlap,
    )