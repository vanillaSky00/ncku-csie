# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

HW3 is a personal knowledge RAG (Retrieval-Augmented Generation) system. The pipeline is:

```
data_update.py → [Chunking + Embedding] → Vector Store (ChromaDB / pgvector)
                                                ↓
rag_query.py → Session → Hands (retrieve) + Brain (generate) → Answer
                                                ↓
skill_builder.py → skill.md (Agent-ready knowledge file)
```

## Setup

```bash
cp .env.example .env          # fill in BRAIN_API_KEY and BRAIN_API_BASE
uv sync                       # creates .venv + installs from uv.lock
uv sync --extra obs           # also install observability extras (langsmith, ragas, etc.)
```

`requirements.txt` mirrors `pyproject.toml` constraints and is kept for grading/CI. After changing `pyproject.toml` dependencies, regenerate it:
```bash
uv export --format requirements-txt --no-hashes > requirements.txt
```

For pgvector (optional, not needed for HW3 default):
```bash
docker-compose up -d
```

## Running the System

```bash
# Index from default directory (data/raw/)
python data_update.py

# Index specific sources (URL, local path, or arXiv ID — repeatable)
python data_update.py --locator path/to/doc.pdf --locator https://arxiv.org/abs/2301.00001

# Index all supported files (.pdf, .md, .txt) in a directory
python data_update.py --dir data/raw

# Force reprocess everything (ignore hash cache)
python data_update.py --rebuild

# Interactive RAG query CLI
python rag_query.py

# Single query
python rag_query.py --query "your question here" --verbose

# Generate skill.md from the RAG system
python skill_builder.py

# Generate skill.md with a specific model override
python skill_builder.py --model gemini-2.5-flash --output skill.md
```

## Architecture

The codebase enforces strict layer separation:

### `core/`
- **[config.py](core/config.py)** — Single source of truth for all config via Pydantic Settings. Five sub-groups: `BrainSettings` (`BRAIN_*`), `HandsSettings` (`HANDS_*`), `SessionSettings` (`SESSION_*`), `ObsSettings` (`OBS_*`). Access via `get_settings()` singleton.
- **[registry.py](core/registry.py)** — The only file allowed to import adapters. `build_brain()`, `build_fallback_brain()`, `build_hands()` wire up adapters from settings and attach tracing decorators.

### `brain/`
- **[brain_interface.py](brain/brain_interface.py)** — `BrainProtocol` (structural typing). `BrainResponse` dataclass.
- **[adapters/litellm_brain.py](brain/adapters/litellm_brain.py)** — Only file that imports `litellm`. Add new providers here + register in `registry._instantiate_brain()`.

### `hands/`
- **[hand_interface.py](hands/hand_interface.py)** — `HandProtocol`, `HandResult`, `Chunk` dataclasses.
- **[adapters/chroma_hand.py](hands/adapters/chroma_hand.py)** — ChromaDB + SentenceTransformer. Only file that imports these.
- **[adapters/bm25_hand.py](hands/adapters/bm25_hand.py)** — BM25 sparse retrieval.
- **[adapters/reranker_hand.py](hands/adapters/reranker_hand.py)** — Cross-encoder reranker (appended last in hands list).
- To add a new hand: create `hands/adapters/<name>_hand.py`, add an `elif` in `registry._instantiate_hand()`, and set `HANDS_ORDER` in `.env`.

### `session/`
- **[session.py](session/session.py)** — Owns the query loop. Knows only `BrainProtocol` and `HandProtocol` — no vendor imports. Each `turn()` runs: plan → retrieve → generate → critic loop. Uses RRF (Reciprocal Rank Fusion) to merge chunks from multiple hands.
- **[exceptions.py](session/exceptions.py)** — `BrainFailure(retryable)` and `HandFailure(hand_name, retryable)`.

### `ingestion/`
- **[source_interface.py](ingestion/source_interface.py)** — `SourceProtocol` and `RawDocument` dataclass. All source adapters return `RawDocument`; downstream pipeline never sees source-specific types.
- **[adapters/](ingestion/adapters/)** — `arxiv_source.py`, `pdf_source.py`, `markdown_source.py`, `web_source.py`. Same adapter pattern as `hands/`: add a new file + `elif` in `registry.build_sources()`, set `INGEST_SOURCES` in `.env`.
- **[adapters/pipeline.py](ingestion/adapters/pipeline.py)** — `IngestionPipeline`: routes locators → source adapter → `cleaner.clean()` → `chunker.chunk()` → `hand.index()`. Implements hash-based incremental updates (skips unchanged files); `--rebuild` clears the cache. Hash store lives at `data/.file_hashes`.
- **[chunker.py](ingestion/chunker.py)** / **[cleaner.py](ingestion/cleaner.py)** — text transforms with an abstraction layer. Any package (vendor or custom) may be used as a chunking/cleaning backend, but it must be wrapped behind the `chunk(doc, strategy=...)` interface so the pipeline never depends on a specific library directly. This allows swapping between a third-party implementation and a custom one without touching the pipeline.
- To add a new source: create `ingestion/adapters/<name>_source.py`, add an `elif` in `registry.build_sources()`, and set `INGEST_SOURCES` in `.env`.

### `observability/`
- **[tracer.py](observability/tracer.py)** — `trace_brain()` and `trace_hand()` decorators. Applied in `registry.py`, never inside adapters. LangSmith integration is opt-in via `OBS_LANGSMITH_ENABLED=true`.

## Key Design Rules

- **No vendor imports in `session/`, `core/`, or `ingestion/pipeline.py`** — vendor code lives only in `brain/adapters/`, `hands/adapters/`, and `ingestion/adapters/`. In `ingestion/chunker.py` and `ingestion/cleaner.py`, any package is allowed but must be wrapped behind the public `chunk()`/`clean()` interface — the pipeline only calls the interface, never the underlying library directly.
- **Swap hands/brain/sources via env vars** — `HANDS_ORDER=pgvector,bm25`, `BRAIN_MODEL=gpt-4o`, or `INGEST_SOURCES=pdf,web`, zero code change.
- **`BRAIN_PROVIDER=litellm` requires `BRAIN_API_BASE`** — validated at startup by `Settings.cross_validate()`.
- **Tracing is applied in `registry.py`**, not inside adapters — adapters stay clean.
- **Reranker is a special hand** — always appended last by `build_hands()`; `IngestionPipeline` indexes into all non-reranker hands (filters by `hand.name != "cross_encoder_reranker"`), so adding bm25 or pgvector to `HANDS_ORDER` automatically makes them receive chunks at ingest time.
- **`IngestionSettings`** is defined in [config.py](core/config.py) but must be added to the root `Settings` class as `ingestion: IngestionSettings = Field(default_factory=IngestionSettings)` to take effect.
- All settings are read from `.env` (local) or real env vars (Docker/CI). `get_settings()` is an `lru_cache` singleton; use `override_settings()` in tests.

## Testing Config Override

```python
from core.config import override_settings, get_settings, Settings, BrainSettings

override_settings(Settings(brain=BrainSettings(model="mock")))
try:
    # ... test code ...
finally:
    get_settings.cache_clear()
```

## Required Files (Grading)

`data_update.py`, `rag_query.py`, `skill_builder.py`, `skill.md`, `README.md`, `requirements.txt`, `.env.example` — missing any = 0 points. `data/` must contain ≥ 20 source documents before chunking.
