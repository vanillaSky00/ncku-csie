# ADR-001: Personal Knowledge RAG System Architecture

**Status:** Accepted <br>
**Date:** 2026-04-13 <br>
**Deciders:** vanillasky <br>



## Context

We are building a personal knowledge RAG (Retrieval-Augmented Generation) system that allows a user to index their own documents and query them conversationally. The system must:

1. **Ingest heterogeneous sources** — PDFs, Markdown files, plain text, web pages, and arXiv papers — with incremental update support (skip unchanged files).
2. **Retrieve relevant context** — using both dense vector search and sparse keyword search, with optional cross-encoder reranking to improve precision.
3. **Generate grounded answers** — via an LLM brain that reasons over retrieved context, cites sources, and self-critiques before returning an answer.
4. **Remain vendor-agnostic** — the student/developer must be able to swap the vector store, embedding model, or LLM without touching business logic.
5. **Stay operationally simple** — the system should run locally with no infrastructure (no Kubernetes, no managed cloud services required) while remaining promotable to Docker or a cloud environment.
6. **Support observability opt-in** — tracing and evaluation (LangSmith, Arize Phoenix, RAGAs) should be available but not required to run the system.

The architecture must also satisfy a strict layer-separation constraint imposed by the course: no vendor imports in session logic, configuration, or the ingestion pipeline coordinator.



## Decision

We adopt a **four-layer adapter architecture** with a strict dependency rule: vendor code lives only in leaf adapter files. The layers are: **Ingestion**, **Retrieval (Hands)**, **Generation (Brain)**, and **Orchestration (Session)**, wired together by a central **Registry** and configured through a **Pydantic Settings** singleton.

---

### Layer 1 — Configuration (`core/`)

| Component | Choice | Rationale |
|---|---|---|
| **Config system** | `pydantic-settings` with `lru_cache` singleton | Single source of truth for all settings. Each sub-group (`BrainSettings`, `HandsSettings`, `SessionSettings`, `ObsSettings`, `IngestionSettings`) reads its own env-prefix, so settings stay namespaced and never conflict. |
| **Provider wiring** | `core/registry.py` — the only file allowed to import adapters | Centralises adapter construction and tracing decoration. Session and pipeline never see vendor types. `HANDS_ORDER=pgvector,bm25` in `.env` is the only change needed to swap the retrieval backend. |
| **Cross-validation** | `Settings.cross_validate()` model validator | Catches impossible combinations at startup (e.g., `litellm` provider without `BRAIN_API_BASE`, `pgvector` in `HANDS_ORDER` without a DSN). Fails loud with a clear message rather than silently mid-request. |

**Key design rule:** `session/`, `core/`, and `ingestion/pipeline.py` contain zero vendor imports. All vendor contact is deferred to `brain/adapters/`, `hands/adapters/`, and `ingestion/adapters/`.

---

### Layer 2 — Ingestion (`ingestion/`)

| Component | Choice | Rationale |
|---|---|---|
| **Source adapters** | `arxiv_source`, `pdf_source`, `markdown_source`, `web_source` | Each implements `SourceProtocol` and returns `RawDocument`. The pipeline never sees source-specific types — clean boundary for adding new sources. |
| **Pipeline coordinator** | `IngestionPipeline` (no vendor imports) | Routes locators to the correct source adapter, calls `cleaner.clean()` and `chunker.chunk()`, then hands chunks to the index hand. Owns the hash-based incremental update cache (`data/.file_hashes`). |
| **Chunking strategy** | Recursive text splitting (default 800 tokens, 100 overlap) | Recursive splitting respects paragraph/sentence boundaries better than fixed-size splitting, reducing mid-sentence chunk breaks. Configurable via `INGEST_CHUNK_SIZE` and `INGEST_CHUNK_OVERLAP`. |
| **Incremental updates** | MD5 hash of file contents (or locator string for URLs) | Skips unchanged documents on subsequent runs. `--rebuild` clears the cache and reprocesses everything. Keeps re-indexing fast for large corpora. |

---

### Layer 3 — Retrieval (Hands, `hands/`)

| Component | Choice | Rationale |
|---|---|---|
| **Primary vector store** | ChromaDB (`chroma_hand.py`) — HW3 default | Pure-Python, no server required. Persists to disk at `./docker/chromadb`. Sufficient for personal-scale corpora (thousands of documents). |
| **Embedding model** | `paraphrase-multilingual-MiniLM-L12-v2` (SentenceTransformers, local) | Free, runs fully offline, multilingual. No API calls or costs for embedding. Shared across all hands that need dense vectors. |
| **Sparse retrieval** | BM25 (`bm25_hand.py`) | Keyword-overlap retrieval complements dense search for exact-match queries (names, IDs, technical terms) where cosine similarity underperforms. |
| **Production swap** | pgvector (`pgvector_hand.py`) — available via `HANDS_ORDER=pgvector,bm25` | When promoted to Docker or a managed Postgres instance, swapping `HANDS_ORDER` in `.env` switches the vector backend with zero code changes. |
| **Reranker** | Cross-encoder (`reranker_hand.py`, `cross-encoder/ms-marco-MiniLM-L-6-v2`) | Second-stage reranking after first-stage retrieval improves precision at the cost of latency. Runs locally. Always appended last by `build_hands()`; the pipeline identifies and skips it when selecting the index hand. |
| **Multi-hand fusion** | Reciprocal Rank Fusion (RRF, k=60) in `Session._rrf_merge()` | Merges ranked lists from Chroma and BM25 into a single deduplicated ranking without requiring score calibration across different retrieval systems. |

---

### Layer 4 — Generation (Brain, `brain/`)

| Component | Choice | Rationale |
|---|---|---|
| **Default provider** | LiteLLM (`litellm_brain.py`) via a teacher proxy | LiteLLM's unified interface lets any OpenAI-compatible model be used by changing `BRAIN_MODEL` in `.env`. The teacher proxy handles auth and rate limiting for the course environment. |
| **Direct providers** | OpenAI (`openai_brain.py`), Anthropic (`anthropic_brain.py`) | Available as `BRAIN_PROVIDER=openai` or `BRAIN_PROVIDER=anthropic` for personal API keys. Adding a new provider requires only a new adapter file and one `elif` in `registry._instantiate_brain()`. |
| **Fallback brain** | Configurable via `BRAIN_FALLBACK_MODEL` | Session automatically retries with the fallback model when the primary raises a retryable `BrainFailure`. Zero-code resilience against model downtime. |

---

### Layer 5 — Orchestration (Session, `session/`)

| Component | Choice | Rationale |
|---|---|---|
| **Query loop** | `Session.turn()`: plan → retrieve → generate → critic | Structured loop gives each step a defined failure mode. The plan step decomposes queries for multi-hop retrieval; the critic step retries generation if self-assessed groundedness score is too low. |
| **Query planning** | Brain-based decomposition into 1–3 sub-queries | Improves recall for complex questions by generating multiple retrieval angles. Degrades gracefully to the original query if planning fails. |
| **Critic loop** | Brain scores its own answer 1–5 for groundedness | Detects low-quality generations and triggers a wider retrieval pass before re-generating. Configurable threshold via `SESSION_CRITIC_THRESHOLD`. |
| **Conversation history** | In-memory list of turns (capped at `SESSION_HISTORY_LIMIT`) | Passed to the brain at generation time for multi-turn coherence. Not persisted across process restarts (personal tool scope). |

---

### Observability (`observability/`)

| Component | Choice | Rationale |
|---|---|---|
| **Tracing** | LangSmith (opt-in via `OBS_LANGSMITH_ENABLED=true`) | Traces every brain and hand call. Applied in `registry.py` via `trace_brain()` / `trace_hand()` decorators — adapters stay clean and unaware of tracing. |
| **Embedding drift / retrieval viz** | Arize Phoenix (opt-in) | Visual inspection of retrieval quality and embedding distributions. Disabled by default. |
| **Answer quality scoring** | RAGAs (enabled by default, `OBS_RAGAS_SAMPLE_RATE=1.0`) | Faithfulness and recall scoring per query. Runs locally; no external account needed. |



## Module Structure

```
hw3_upload/
├── core/
│   ├── config.py          # Pydantic settings singleton (5 sub-groups)
│   └── registry.py        # Adapter factory + tracing injection
├── brain/
│   ├── brain_interface.py # BrainProtocol, BrainResponse
│   └── adapters/
│       ├── litellm_brain.py
│       ├── openai_brain.py
│       └── anthropic_brain.py (future)
├── hands/
│   ├── hand_interface.py  # HandProtocol, HandResult, Chunk
│   └── adapters/
│       ├── chroma_hand.py
│       ├── bm25_hand.py
│       ├── pgvector_hand.py
│       └── reranker_hand.py
├── session/
│   ├── session.py         # Query loop (no vendor imports)
│   └── exceptions.py      # BrainFailure, HandFailure
├── ingestion/
│   ├── source_interface.py # SourceProtocol, RawDocument
│   ├── chunker.py
│   ├── cleaner.py
│   └── adapters/
│       ├── pipeline.py    # IngestionPipeline (no vendor imports)
│       ├── arxiv_source.py
│       ├── pdf_source.py
│       ├── markdown_source.py
│       └── web_source.py
├── observability/
│   └── tracer.py          # trace_brain(), trace_hand() decorators
├── data_update.py         # CLI: ingest documents
├── rag_query.py           # CLI: interactive query
└── skill_builder.py       # CLI: export skill.md
```



## Consequences

**Positive:**

- **Zero vendor lock-in in orchestration.** Session and pipeline code never imports a vendor library; swapping ChromaDB for pgvector, or LiteLLM for OpenAI direct, requires only an `.env` change.
- **Incremental ingestion.** Hash-based change detection means re-running `data_update.py` is fast — only new or modified documents are re-chunked and re-indexed.
- **Hybrid retrieval.** RRF fusion of dense (Chroma) and sparse (BM25) results is meaningfully more robust than either alone, especially for technical documents with exact-match terms.
- **Self-healing query loop.** The plan → retrieve → generate → critic cycle catches low-quality answers before returning them, without requiring external evaluation infrastructure.
- **Observability is opt-in.** The system runs with zero external accounts in the default configuration; tracing and evaluation activate incrementally as needed.

**Negative / Trade-offs:**

- **Local embedding model size.** `paraphrase-multilingual-MiniLM-L12-v2` (~470 MB) is downloaded on first run and kept in memory. On memory-constrained machines this adds startup cost.
- **ChromaDB persistence ceiling.** ChromaDB's file-based persistence is not designed for concurrent writes or very large corpora (millions of chunks). For production use, the pgvector swap path exists but requires a running Postgres instance.
- **In-memory conversation history.** Conversation history is not persisted across process restarts. Multi-session continuity requires an external store (not in scope for HW3).
- **Critic loop latency.** Each critic evaluation adds one LLM call per turn. At low `SESSION_CRITIC_THRESHOLD` values this increases p99 latency noticeably.
- **BM25 index is rebuilt in memory.** The BM25 hand re-builds its index from the ChromaDB store on each retrieval call. This is acceptable for small corpora but will be slow at scale.
- **LiteLLM proxy dependency.** The default `litellm` provider requires `BRAIN_API_BASE` to point to a running proxy. If the proxy is unavailable, the system cannot generate answers (fallback brain can mitigate if configured).



## Alternatives Considered

### A. Monolithic script (no layer separation)
**Rejected.** A single script mixing ChromaDB calls, LiteLLM calls, and chunking logic would be unswappable — every vendor change requires editing business logic. The adapter pattern costs a few extra files but pays off the moment a second vector store or LLM provider is needed.

### B. LangChain / LlamaIndex as the orchestration framework
**Rejected.** These frameworks abstract the retrieval and generation loop behind their own abstractions, making it harder to reason about the system or implement custom behaviour (RRF, critic loop, query planning). Building the session loop explicitly gives full control and keeps the dependency surface small.

### C. Dedicated vector database (Pinecone / Weaviate / Qdrant)
**Deferred.** A managed vector database adds setup overhead, API costs, and network latency for a personal-scale system. ChromaDB on disk is sufficient for hundreds of documents. The pgvector path provides a clear promotion route when data volume justifies it.

### D. OpenAI Embeddings API instead of local SentenceTransformers
**Rejected.** API-based embeddings require an internet connection for every index and query operation, add per-token cost, and create a runtime dependency. A local embedding model runs offline and at zero marginal cost. The multilingual MiniLM model is adequate for the target corpus sizes.

### E. pgvector from the start (skip ChromaDB)
**Rejected for HW3.** pgvector requires a running Postgres instance (via Docker Compose). ChromaDB requires no server and works out of the box with `uv sync`. The swap path (`HANDS_ORDER=pgvector,bm25`) is available for anyone who wants it.

### F. Stateless request/response API (FastAPI) instead of a CLI session loop
**Deferred.** A REST API would be appropriate if multiple users or a frontend needed to consume the RAG system. For a personal knowledge tool operated via CLI, the session-based loop is simpler to run and debug. The session layer is already interface-separated; wrapping it in FastAPI routes would be straightforward.
