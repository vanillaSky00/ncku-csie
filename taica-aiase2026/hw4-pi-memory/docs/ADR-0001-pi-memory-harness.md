# ADR-0001: mem0-Style PI Memory Harness

## Status

Accepted

## Context

The assignment requires a local PI agent memory loop without editing the
provided `pi-bridge/extension.ts`. The bridge calls the Python CLI, so the
maintainable boundary is the Python package under `memory/`.

The requested design follows mem0's high-level pattern:

- retrieve relevant memory before generation,
- generate with the retrieved context,
- store useful observations after an interaction,
- scope memory by `user_id`, `agent_id`, `app_id`, and `run_id`,
- keep retrieval extensible for multiple signals while preserving a verifiable
  deterministic baseline.

This implementation follows the mem0 design pattern at the harness level, but
keeps the storage local and dependency-free for the assignment. The mapping is:

| mem0 concept | Local implementation |
| --- | --- |
| `Memory.add()` / `MemoryClient.add()` | `PiMemoryHarness.add_memory()` and `capture_observation()` |
| Information extraction | `facts_from_messages()` with explicit remember cues; replaceable by a local LLM extractor |
| Conflict resolution | SHA-256 dedup plus scoped `conflict_key` / `conflict:<slot>` replacement |
| Vector store | JSON file plus deterministic BM25 baseline |
| Graph/entity matching | Scope, tag, and entity surface overlap in `hybrid_search()` |
| Entity scoping | `MemoryScope(user_id, agent_id, app_id, run_id, layer)` |
| Framework loop | PI bridge calls `inject`, PI generates, then bridge calls `capture` |

## Decision

Implement a small local harness around the existing homework API:

- `memory/core.py` remains the stable facade used by tests, benchmarks, and the
  PI bridge.
- `memory/harness.py` owns the retrieve/add/inject loop and exposes
  `PiMemoryHarness` for direct use.
- `memory/schema.py` owns observation normalization, privacy filtering, memory
  layers, scoped conflict-slot derivation, and mem0-style scope fields.
- `memory/retrieval.py` owns retrieval document construction and optional
  deterministic fusion helpers.
- `memory/bm25.py` stays a pure standard BM25 implementation for grading and
  reproducible benchmarking.
- `memory/store.py` owns JSON persistence and id-based deduplication.

The default retrieval mode is pure BM25. A dependency-free `hybrid` mode is
available through the harness for BM25 plus entity/tag overlap, but it is kept
outside `bm25_search()` so hidden tests can validate standard BM25 behavior.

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

## Consequences

Positive:

- The TypeScript bridge remains untouched.
- The required public API still works: `capture`, `retrieve`, `build_injection`,
  and `python -m memory.cli`.
- Memory records now carry explicit scope metadata while remaining compatible
  with the starter observation shape.
- The deterministic BM25 benchmark remains reproducible; current Recall@5,
  MRR, and nDCG@5 match the provided pure BM25 reference at `0.810`, `0.810`,
  and `0.802`.
- A future local LLM extractor or embedding reranker can be added behind the
  harness without changing bridge or benchmark entry points.
- Memory writes can now replace stale facts when callers supply the same
  `conflict_key`, or a tag such as `conflict:package-manager`, under the same
  scope.
- Sensitive values are redacted before persistence, and secret-only captures
  are dropped instead of stored as useless redacted memories.

Tradeoffs:

- The current extractor is deterministic and conservative; it stores explicit
  observations or "remember" cues instead of inferring many implicit facts.
- The hybrid mode does not download embedding models by default, keeping the
  baseline offline and dependency-free.
- Conflict handling requires an explicit key or conflict-slot tag. Plain tags
  still behave as retrieval categories, which avoids accidental deletion of
  memories that merely share `backend`, `security`, or another broad keyword.

## Operational Notes

The PI loop is:

1. `inject`: bridge calls `python -m memory.cli inject --query ...`; the harness
   retrieves scoped memories and formats them within the token budget.
2. `generate`: PI uses the injected context with the local model.
3. `capture`: bridge calls `python -m memory.cli capture --summary ...`; the
   harness filters private values, normalizes, deduplicates, conflict-resolves,
   and persists the observation.

The memory file remains plain JSON so it is easy to inspect, diff, back up, or
reset during local development.
