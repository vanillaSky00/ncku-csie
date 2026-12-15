# session/session.py
"""
Session owns the loop. It knows only:
  - BrainProtocol interface
  - HandProtocol interface
  - HandFailure / BrainFailure exceptions
Nothing else. No litellm. No chromadb. No sentence_transformers.
"""
from dataclasses import dataclass, field
from brain.brain_interface import BrainProtocol, BrainResponse
from hands.hand_interface import HandProtocol, HandResult, Chunk
from session.exceptions import BrainFailure, HandFailure

@dataclass
class SessionConfig:
    max_hand_retries:  int   = 3      # attempts across different hands
    max_brain_retries: int   = 1      # brain retries before fallback
    top_k_retrieve:    int   = 5
    top_k_first_stage: int   = 20     # for RRF pre-fetch
    critic_threshold:  int   = 3      # retry answer if critic score < this
    verbose:           bool  = False  # print retrieved chunks alongside the answer

class Session:
    def __init__(
        self,
        brain:          BrainProtocol,
        hands:          list[HandProtocol],
        fallback_brain: BrainProtocol | None = None,
        cfg:            SessionConfig         = SessionConfig(),
    ):
        self._brain          = brain
        self._fallback_brain = fallback_brain
        self._hands          = hands          # ordered — try in sequence on failure
        self._cfg            = cfg
        self._history:  list[dict] = []       # conversation memory

    # ── Public entry point ─────────────────────────────────────────────

    def turn(self, user_query: str) -> str:
        """Process one user turn. Returns final answer string."""
        self._history.append({"role": "user", "content": user_query})

        # 1. Plan
        sub_queries = self._plan(user_query)

        # 2. Retrieve (with recovery)
        chunks = self._retrieve_with_recovery(sub_queries)

        # 3. Generate (with fallback brain)
        answer = self._generate_with_fallback(user_query, chunks)

        # 4. Critic loop
        answer = self._critic_loop(user_query, answer, chunks)

        self._history.append({"role": "assistant", "content": answer})

        if self._cfg.verbose:
            self._print_chunks(chunks)

        return answer

    # ── Brain steps ────────────────────────────────────────────────────

    def _plan(self, query: str) -> list[str]:
        """Ask brain to decompose query. Falls back to original query on any failure."""
        try:
            resp = self._brain.chat([
                {"role": "system",
                 "content": "Decompose the query into 1–3 sub-queries. "
                             "Return a JSON array of strings only."},
                {"role": "user", "content": query}
            ], max_tokens=200)
            import json, re
            clean = re.sub(r"```json|```", "", resp.content).strip()
            return json.loads(clean)
        except Exception:
            return [query]   # graceful degradation

    def _generate_with_fallback(
        self, query: str, chunks: list[Chunk]
    ) -> str:
        context = self._format_context(chunks)
        messages = [
            {"role": "system",
             "content": (
                 "Answer only from the provided context. "
                 "Cite as [Source N]. "
                 "If not in context, say so."
             )},
            *self._history[:-1],   # conversation history
            {"role": "user",
             "content": f"Context:\n{context}\n\nQuestion: {query}"}
        ]

        for attempt, brain in enumerate([self._brain, self._fallback_brain]):
            if brain is None:
                continue
            try:
                return brain.chat(messages).content
            except BrainFailure as e:
                if not e.retryable or attempt == 1:
                    raise
                print(f"[Session] Brain failed ({e}), trying fallback brain...")

        return "I was unable to generate an answer due to a model error."

    def _critic_loop(
        self, query: str, answer: str, chunks: list[Chunk], max_iter: int = 2
    ) -> str:
        for _ in range(max_iter):
            try:
                resp = self._brain.chat([
                    {"role": "system",
                     "content": "Score this answer 1–5 for groundedness in the context. "
                                 "Return only a digit."},
                    {"role": "user",
                     "content": f"Q: {query}\nA: {answer}\n"
                                 f"Context[0]: {chunks[0].text[:400] if chunks else ''}"}
                ], max_tokens=4)
                score = int(resp.content.strip()[0])
            except Exception:
                break   # critic failed — accept answer

            if score >= self._cfg.critic_threshold:
                break

            # Score too low — widen retrieval and regenerate
            print(f"[Session] Critic score {score} < {self._cfg.critic_threshold}, retrying...")
            chunks = self._retrieve_with_recovery([query], k=self._cfg.top_k_retrieve + 5)
            answer = self._generate_with_fallback(query, chunks)

        return answer

    # ── Hand recovery ──────────────────────────────────────────────────

    def _retrieve_with_recovery(
        self, queries: list[str], k: int | None = None
    ) -> list[Chunk]:
        """
        Try each hand in registry order.
        On HandFailure, log and try the next one.
        Returns merged + deduplicated chunks from all successful hands.
        If ALL hands fail, raises the last HandFailure.
        """
        k          = k or self._cfg.top_k_retrieve
        all_chunks: list[Chunk] = []
        last_error: HandFailure | None = None

        for hand in self._hands:
            if not hand.health_check():
                print(f"[Session] Hand '{hand.name}' failed health check — skipping")
                continue
            try:
                for query in queries:
                    result = hand.retrieve(query, k=k)
                    all_chunks.extend(result.chunks)
            except HandFailure as e:
                last_error = e
                print(f"[Session] Hand '{e.hand_name}' failed: {e} — trying next hand")
                if not e.retryable:
                    continue

        if not all_chunks:
            if last_error:
                raise last_error
            return []

        return self._rrf_merge(all_chunks, k=k)

    # ── Utilities ──────────────────────────────────────────────────────

    @staticmethod
    def _rrf_merge(chunks: list[Chunk], k: int = 5) -> list[Chunk]:
        """Reciprocal Rank Fusion across chunks from multiple hands.

        RRF score replaces the raw retriever score on each returned chunk so
        callers (e.g. --verbose display) always see a meaningful positive value.
        """
        from dataclasses import replace as dc_replace
        seen:   dict[str, Chunk] = {}
        scores: dict[str, float] = {}
        K = 60

        for rank, chunk in enumerate(chunks):
            key = chunk.text[:120]   # dedup key
            if key not in seen:
                seen[key]   = chunk
                scores[key] = 0.0
            scores[key] += 1.0 / (K + rank)

        top = sorted(scores, key=scores.__getitem__, reverse=True)[:k]
        return [dc_replace(seen[t], score=round(scores[t], 4)) for t in top]

    @staticmethod
    def _format_context(chunks: list[Chunk]) -> str:
        return "\n\n---\n\n".join(
            f"[Source {i+1} | {c.source} p.{c.page} | {c.ctype}]\n{c.text}"
            for i, c in enumerate(chunks)
        )

    @staticmethod
    def _print_chunks(chunks: list[Chunk]) -> None:
        print("\n\n── Retrieved Chunks ──────────────────────────────────")
        for i, c in enumerate(chunks):
            print(f"\n[{i+1}] score={c.score:.3f} | {c.source} p.{c.page}")
            print(c.text[:300] + ("…" if len(c.text) > 300 else ""))
        print("──────────────────────────────────────────────────────")