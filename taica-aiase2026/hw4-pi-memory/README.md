# AIASE2026 HW4 - PI Memory Harness

影片連結：

https://youtu.be/v-6poL_yFmg

And the report: 
[REPORT](REPORT.md)

This project implements a local, persistent memory layer for a PI coding agent.
The goal is to let the agent remember useful project facts across sessions:

1. capture useful observations,
2. store them in a local JSON memory file,
3. retrieve relevant memories with BM25,
4. inject the retrieved context back into PI before the next task.

The implementation is inspired by mem0's memory loop, but stays dependency-free
for the homework baseline. Storage is local JSON, retrieval is deterministic
BM25 by default, and optional harness logic supports scope filtering, privacy
filtering, and conflict replacement.

## Features

- Persistent JSON memory store with restart-safe loading.
- SHA-256 deduplication for repeated observations.
- Deterministic BM25 retrieval for reproducible tests and benchmarks.
- Injection formatting with a token budget.
- mem0-style scope fields: `user_id`, `agent_id`, `app_id`, `run_id`, `layer`.
- Privacy filtering that redacts common credential patterns before storage.
- Conflict detection with explicit `conflict_key` or `conflict:<slot>` tags.
- PI bridge integration through `python -m memory.cli`.

## Quick Start

```bash
pip install -r requirements.txt
pytest -q
```

Run the default benchmark:

```bash
python benchmark/run_benchmark.py --k 5 --per-query
```

Run the larger benchmark:

```bash
python benchmark/run_benchmark.py \
  --corpus corpus_large.jsonl \
  --queries queries_large.jsonl \
  --k 5 \
  --per-query
```

## CLI Usage

Capture one memory:

```bash
python -m memory.cli capture \
  --summary "This project uses pnpm" \
  --session demo \
  --tags tooling
```

Capture a memory that should replace older facts in the same slot:

```bash
python -m memory.cli capture \
  --summary "Package manager is pnpm" \
  --session demo \
  --tags conflict:package-manager
```

Retrieve memories:

```bash
python -m memory.cli retrieve --query "how do I run this project?" --k 5
```

Build injection text:

```bash
python -m memory.cli inject --query "run tests" --budget 2000
```

## PI Demo

Run PI from this repository root so Python can import the `memory` package:

```bash
PYTHONPATH=. pi -e ./pi-bridge/extension.ts
```

The TypeScript bridge calls the Python CLI:

- `inject` before the agent starts a task,
- `capture` when the agent records a memory.

## Project Layout

```text
memory/
  bm25.py       Deterministic BM25 implementation
  store.py      Persistent JSON store, dedup, conflict replacement
  schema.py     Observation normalization, scopes, privacy filtering
  retrieval.py  Retrieval document construction and optional hybrid helper
  harness.py    mem0-style capture/store/retrieve/inject service boundary
  core.py       Public facade used by tests, benchmark, and CLI
  cli.py        CLI called by the PI bridge

benchmark/
  run_benchmark.py
  corpus.jsonl / queries.jsonl
  corpus_large.jsonl / queries_large.jsonl

docs/
  ADR-0001-pi-memory-harness.md
```

## Design

The design follows a mem0-style loop: retrieve relevant memory before
generation, let the agent answer, then capture useful observations afterward.
The local version keeps the implementation small and deterministic so the core
homework behavior can be tested reliably.

### Architecture

```mermaid
flowchart LR
    PI[PI agent runtime] --> Bridge[pi-bridge extension]
    Bridge --> CLI[python -m memory.cli]
    CLI --> Core[memory.core facade]
    Core --> Harness[PiMemoryHarness]
    Harness --> Schema[schema normalization and scopes]
    Harness --> Retrieval[BM25 or hybrid retrieval]
    Harness --> Store[JsonStore]
    Store --> Disk[(memory JSON file)]

    Retrieval --> BM25[bm25_search]
    Retrieval --> Entity[entity and tag overlap]
```

### Add Pipeline

```mermaid
flowchart TD
    A[Messages or observation] --> B[Extract facts]
    B --> C[Privacy filter]
    C --> D{Mostly only a secret?}
    D -- yes --> E[Skip write]
    D -- no --> F[Redact sensitive values]
    F --> G[Normalize observation and scope]
    G --> H[Attach explicit or tag-derived conflict_key]
    H --> I{Duplicate id?}
    I -- yes --> J[Skip write]
    I -- no --> K{Scoped conflict_key match?}
    K -- yes --> L[Replace older memory]
    K -- no --> M[Append new memory]
    L --> N[Persist JSON]
    M --> N
```

### Search Pipeline

```mermaid
flowchart TD
    Q[Query] --> F[Apply scope filters]
    F --> D[Build retrieval documents]
    D --> M{Retrieval mode}
    M -- bm25 --> B[Standard BM25]
    M -- hybrid --> H[BM25 plus entity/tag overlap]
    B --> R[Ranked memory hits]
    H --> R
    R --> I[Format injection within token budget]
```

### PI Interaction Loop

```mermaid
sequenceDiagram
    participant User
    participant PI as PI agent
    participant Bridge as PI bridge
    participant CLI as memory.cli
    participant Harness as PiMemoryHarness
    participant Store as JsonStore

    User->>PI: New task
    PI->>Bridge: before_agent_start
    Bridge->>CLI: inject(query, budget)
    CLI->>Harness: search_memory(query, filters)
    Harness->>Store: load scoped observations
    Store-->>Harness: observations
    Harness-->>CLI: formatted memory context
    CLI-->>Bridge: injection text
    Bridge-->>PI: add context
    PI-->>User: generated response
    PI->>Bridge: remember tool or capture event
    Bridge->>CLI: capture(summary, session, tags)
    CLI->>Harness: capture_observation(obs)
    Harness->>Store: dedup or conflict-resolve, then persist
```

## Privacy And Conflict Handling

Privacy filtering is done before persistence. Common secret shapes such as
`sk-...`, GitHub tokens, Slack tokens, AWS keys, bearer tokens, private keys,
payment-card-like numbers, and `password=...` assignments are redacted. If a
memory is only a secret value, it is skipped.

Conflict detection uses explicit slots. A memory with `conflict_key` or a tag
like `conflict:package-manager` replaces an older memory only when both the slot
and scope match. Plain tags such as `backend` or `security` remain retrieval
metadata and do not delete other memories.

## Benchmark Result

The deterministic BM25 baseline matches the provided reference on the default
benchmark:

- Recall@5: `0.810`
- MRR: `0.810`
- nDCG@5: `0.802`

The larger benchmark result:

- Recall@5: `0.838`
- MRR: `0.826`
- nDCG@5: `0.795`
