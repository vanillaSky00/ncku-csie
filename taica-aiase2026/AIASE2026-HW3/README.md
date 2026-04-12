<div align="center">

# 🔍 Personal Knowledge RAG

**A vendor-agnostic retrieval-augmented generation system for your own documents.**

[![Python](https://img.shields.io/badge/python-3.12+-3776ab?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![uv](https://img.shields.io/badge/pkg-uv-000000?style=flat-square)](https://github.com/astral-sh/uv)
[![ChromaDB](https://img.shields.io/badge/vector_store-ChromaDB-e85d2c?style=flat-square)](https://www.trychroma.com)
[![LiteLLM](https://img.shields.io/badge/LLM-LiteLLM-7c3aed?style=flat-square)](https://docs.litellm.ai)
[![RAGAs](https://img.shields.io/badge/eval-RAGAs-16a34a?style=flat-square)](https://docs.ragas.io)
[![License](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)

<br>

Index your PDFs, Markdown files, web pages, and arXiv papers. Query them conversationally.
Swap the vector store, embedding model, or LLM with a single `.env` change — zero code touches.

<br>

```
data_update.py ──► [clean → chunk → embed] ──► Vector Store
                                                      │
rag_query.py ──► Session: plan → retrieve → generate → critic ──► Answer
                                                      │
skill_builder.py ──────────────────────────────────► skill.md
```

</div>


## Quick start

### 1. Configure

```bash
cp .env.example .env
# Fill in BRAIN_API_KEY and BRAIN_API_BASE
```

### 2. Install

```bash
pip install uv        # if you don't have uv yet
uv sync               # creates .venv + installs from uv.lock
```

### 3. Index your documents

```bash
# Index all files in data/raw/ (PDF, Markdown, plain text)
python data_update.py

# Or pick specific sources — URL, local file, arXiv ID, or a mix
python data_update.py --locator data/raw/my_notes.pdf \
                      --locator https://arxiv.org/abs/2310.11511 \
                      --locator https://docs.anthropic.com/en/docs/about-claude/models
```

### 4. Ask questions

```bash
# Interactive session
python rag_query.py

# Single query
python rag_query.py --query "What are the key ideas in my notes?" --verbose
```

### 5. Export a skill document

```bash
python skill_builder.py                          # writes skill.md
python skill_builder.py --model gemini-2.5-flash # override the model
```


## How the query loop works

Each call to `Session.turn()` runs four stages:

| Stage | What happens |
|---|---|
| **Plan** | The brain decomposes the query into 1–3 sub-queries for broader retrieval coverage. Falls back to the original query on any failure. |
| **Retrieve** | Each sub-query is sent to all active hands (Chroma dense + BM25 sparse). Results are merged with Reciprocal Rank Fusion (RRF) and optionally reranked by a cross-encoder. |
| **Generate** | The brain answers the question grounded only in the retrieved context, citing `[Source N]` for every claim. Conversation history is included for multi-turn coherence. |
| **Critic** | The brain self-scores the answer 1–5 for groundedness. If the score falls below `SESSION_CRITIC_THRESHOLD`, the session widens retrieval and regenerates — up to 2 retries. |

The critic loop is the key innovation: answers are not returned until the model itself confirms they are grounded in the retrieved evidence.


## Hybrid retrieval and RRF

Two complementary retrieval strategies run in parallel on every query:

| Hand | Method | Strength |
|---|---|---|
| `chroma_dense` | Cosine similarity over SentenceTransformer embeddings | Semantic meaning, paraphrase matching |
| `bm25_sparse` | BM25 Okapi term frequency | Exact keyword, names, IDs, acronyms |
| `cross_encoder_reranker` | Cross-encoder scoring (second stage) | Precision: re-scores top-20 candidates |

The results from Chroma and BM25 are merged with **Reciprocal Rank Fusion** (RRF, k=60) before reranking. RRF needs no score calibration — it works purely on rank position, so dense and sparse scores never need to be on the same scale.

```
dense results  [A, C, B, D, …]  ─┐
                                   ├─► RRF merge ─► [A, B, C, …] ─► cross-encoder ─► final top-k
sparse results [B, A, E, C, …]  ─┘
```


## Ingestion pipeline

```
locator (path / URL / arXiv ID)
    │
    ▼
source adapter  ──►  RawDocument
(arxiv / pdf / markdown / web)
    │
    ▼
cleaner.clean()   ─── remove boilerplate, normalise whitespace
    │
    ▼
chunker.chunk()   ─── recursive text split (800 tokens, 100 overlap)
    │
    ▼
hand.index()      ─── embed + upsert into ChromaDB
    │
    ▼
hash store        ─── skip unchanged files on next run
```

Incremental updates are handled by an MD5 hash cache at `data/.file_hashes`. Re-running `data_update.py` only processes new or changed files. Pass `--rebuild` to clear the cache and reprocess everything.

**Supported source types:**

| Flag | Handles |
|---|---|
| `--locator path/to/file.pdf` | PDF (text extraction; `--hi-res` mode for scanned docs) |
| `--locator path/to/file.md` | Markdown and plain text |
| `--locator https://…` | Web pages (trafilatura HTML extraction) |
| `--locator 2310.11511` or `--locator https://arxiv.org/abs/…` | arXiv (fetches abstract + full text) |
| `--dir data/raw/` | All `.pdf`, `.md`, `.txt`, `.rst` files in a directory |
| `--file locators.txt` | Batch: one locator per line |


## Swapping components via `.env`

Every vendor dependency is behind an adapter. Changing a single environment variable swaps the whole layer:

```bash
# Switch the vector store
HANDS_ORDER=pgvector,bm25     # was: chroma,bm25

# Switch the embedding model
HANDS_EMBED_MODEL=all-MiniLM-L6-v2

# Switch the LLM
BRAIN_MODEL=gpt-4o
BRAIN_PROVIDER=openai

# Disable the reranker
HANDS_RERANKER_ENABLED=false
```

No code changes. The registry (`core/registry.py`) reads the settings and constructs the right adapters at startup.


## Observability

All tracing is opt-in and disabled by default — the system runs without any external accounts.

| Tool | What it traces | Enable |
|---|---|---|
| **LangSmith** | Every brain and hand call, token counts, latency | `OBS_LANGSMITH_ENABLED=true` |
| **Arize Phoenix** | Embedding drift, retrieval visualisation | `OBS_PHOENIX_ENABLED=true` |
| **RAGAs** | Faithfulness and recall scoring per query | On by default; `OBS_RAGAS_ENABLED=false` to disable |

Tracing decorators (`trace_brain`, `trace_hand`) are applied in `registry.py` — adapters have no tracing code inside them.


## Skill export

`skill_builder.py` queries the knowledge base with a curated set of eight global questions, then asks the LLM to synthesise the answers into a structured `skill.md`:

- **Overview** — scope and capability boundary
- **Core Concepts** — 5–15 bullet-point definitions
- **Key Trends** — current developments in the indexed corpus
- **Key Entities** — authors, institutions, tools mentioned
- **Methodology & Best Practices**
- **Knowledge Gaps & Limitations**
- **Example Q&A**
- **Source References**

The output is an agent-ready knowledge file: a compact, citable snapshot of everything in the vector store.


## Project structure

```
hw3_upload/
├── core/
│   ├── config.py            # Pydantic settings singleton (5 sub-groups, env-prefixed)
│   └── registry.py          # Only file that imports adapters; applies tracing
├── brain/
│   ├── brain_interface.py   # BrainProtocol (structural), BrainResponse dataclass
│   └── adapters/
│       ├── litellm_brain.py # Default: any model via LiteLLM proxy
│       └── openai_brain.py  # Direct OpenAI
├── hands/
│   ├── hand_interface.py    # HandProtocol, HandResult, Chunk dataclasses
│   └── adapters/
│       ├── chroma_hand.py   # Dense vector retrieval (ChromaDB + SentenceTransformers)
│       ├── bm25_hand.py     # Sparse keyword retrieval (BM25 Okapi)
│       ├── pgvector_hand.py # Production swap-in (PostgreSQL + pgvector)
│       └── reranker_hand.py # Cross-encoder second-stage reranker
├── session/
│   ├── session.py           # Query loop: plan → retrieve → generate → critic
│   └── exceptions.py        # BrainFailure(retryable), HandFailure(hand_name, retryable)
├── ingestion/
│   ├── source_interface.py  # SourceProtocol, RawDocument dataclass
│   ├── chunker.py           # Pure text: recursive and fixed chunking
│   ├── cleaner.py           # Pure text: boilerplate removal, whitespace normalisation
│   └── adapters/
│       ├── pipeline.py      # IngestionPipeline — routes locators, hash cache
│       ├── arxiv_source.py
│       ├── pdf_source.py
│       ├── markdown_source.py
│       └── web_source.py
├── observability/
│   └── tracer.py            # trace_brain(), trace_hand() decorators
├── data_update.py           # CLI entry point: index documents
├── rag_query.py             # CLI entry point: interactive / single query
├── skill_builder.py         # CLI entry point: export skill.md
└── .env.example             # All configurable knobs, documented
```


## Design principles

**No vendor imports outside adapter files.** `session/`, `core/`, and `ingestion/pipeline.py` contain zero vendor imports. The session loop knows only `BrainProtocol` and `HandProtocol` — it is fully testable with mock adapters and never needs to change when a vendor changes.

**Fail loud at startup, not mid-request.** `Settings.cross_validate()` checks for impossible combinations (e.g. `litellm` provider with no `BRAIN_API_BASE`, `pgvector` in `HANDS_ORDER` with no DSN) before any request is served.

**Graceful degradation in the session loop.** If a hand fails its health check, the session skips it and tries the next one. If query planning fails, the session falls back to the original query. If the primary brain raises a retryable failure, the fallback brain is tried automatically.

**Tracing is infrastructure, not application code.** Decorators are applied in `registry.py`, not inside adapters. Adapters are unaware of LangSmith, Phoenix, or any other observability backend.


## Adding a new component

**New LLM provider:**
1. Create `brain/adapters/<name>_brain.py` implementing `BrainProtocol`
2. Add one `elif` in `registry._instantiate_brain()`
3. Set `BRAIN_PROVIDER=<name>` in `.env`

**New retrieval hand:**
1. Create `hands/adapters/<name>_hand.py` implementing `HandProtocol`
2. Add one `elif` in `registry._instantiate_hand()`
3. Add `<name>` to `HANDS_ORDER` in `.env`

**New document source:**
1. Create `ingestion/adapters/<name>_source.py` implementing `SourceProtocol`
2. Add one `elif` in `registry.build_sources()`
3. Add `<name>` to `INGEST_SOURCES` in `.env`


## References

- Lewis et al., [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), NeurIPS 2020
- Robertson & Zaragoza, [The Probabilistic Relevance Framework: BM25 and Beyond](https://dl.acm.org/doi/10.1561/1500000019), 2009
- Cormack et al., [Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods](https://dl.acm.org/doi/10.1145/1571941.1572114), SIGIR 2009
- Es et al., [RAGAS: Automated Evaluation of Retrieval Augmented Generation](https://arxiv.org/abs/2309.15217), 2023
