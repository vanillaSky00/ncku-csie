<div align="center">

# StrayGraph

> *The breath of life for the digital wild.* <br>
> *An emotive wanderer—drifting through, belonging to nowhere.*

[![Status](https://img.shields.io/badge/Status-Prototype-orange.svg)](#)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![CLI: Click](https://img.shields.io/badge/CLI-Click-lightgrey.svg)](https://click.palletsprojects.com/)
[![AI Critique](https://img.shields.io/badge/AI-Anthropic_Claude-7b61ff.svg)](https://www.anthropic.com/)
[![Design: SDD](https://img.shields.io/badge/Architecture-Spec_Driven-success.svg)](#)
[![Dependencies](https://img.shields.io/badge/Core_Dependencies-Zero-brightgreen.svg)](#)
[![Tests](https://img.shields.io/badge/Tests-28%2F28_Passed-brightgreen.svg)](#)

</div>

## 1. Project Overview

### What is StrayGraph?

StrayGraph is a node-based CLI tool for authoring, visualizing, simulating, and AI-critiquing animal NPC behavior graphs. It targets game designers and indie developers building animal-centric games (e.g., *Stray*-like first-person animal worlds) who need to design believable non-verbal NPC behavior without writing code.

The core insight is that animal NPC behavior can be modeled as a directed graph: each **node** is a behavioral state (sleeping, exploring, fleeing) and each **edge** is a trigger-driven transition (noise → alert, hunger → hunt). By making this graph explicit and editable from the command line, designers can iterate on NPC personality without touching game engine code.

### v1.0 — Foundations

v1.0 established the complete authoring loop: **create → edit → visualize → simulate → AI-critique**. It shipped with 11 CLI commands covering graph CRUD (`init`, `add-node`, `add-edge`, `remove-node`, `remove-edge`, `edit-node`), display (`show`, `list`), simulation (`simulate`), and AI analysis (`critique`, `suggest`). All graphs are persisted as individual JSON files under `~/.straygraph/graphs/`, and the entire system runs offline except for the optional Claude-powered AI commands.

### v2.0 — Evolution Summary

v2.0 addresses three friction points identified during v1.0 usage:

1. **Cold-start friction:** Designers had to build every graph from scratch. The new `template` command lets them bootstrap from a built-in `stray_cat` template with 11 nodes and 21 edges in a single command.

2. **Environment-blind simulation:** v1.0 simulations ignored context — the same graph behaved identically in any environment. The new `--context` flag on `simulate` lets designers inject environment variables (`hunger=80`, `time_of_day=night`) that influence which edges fire, producing context-dependent behavior trajectories.

3. **Project-scale disorganization:** With many graphs, `list` became unmanageable. The new tags system (`--tags` on `init`/`edit-graph`, `--tag` filter on `list`) provides lightweight project organization.

Additionally, two quality-of-life commands were added: `edit-edge` (in-place edge property modification, previously requiring remove + re-add) and `edit-graph` (modify graph-level description and tags after creation).

**The key metric:** v2.0 adds 5 new features and 1 new module (`templates.py`), while keeping `storage.py` and `ai_engine.py` completely untouched. No v1.0 output format was altered. All 16 v1.0 test cases pass byte-for-byte on v2.0 code.


## 2. v1.0 Design Decisions (Forward-Looking)

This section explains the architectural decisions made during v1.0 that were specifically chosen to minimize the cost of future extensions — even though the exact v2.0 requirements were unknown at design time. Each decision is listed with its rationale and the v2.0 payoff it enabled.

### 2.1 — `click` over `argparse` for CLI Framework

`argparse` is standard library but its subcommand system makes it tedious to add new commands: you need to manually register subparsers, wire up handler functions, and manage help text. `click` uses a decorator-based approach (`@cli.command()`) where adding a new command is a self-contained function with `@click.option` decorators — no registration boilerplate. This made adding `template`, `edit-edge`, and `edit-graph` in v2.0 as simple as writing three decorated functions with zero changes to existing command definitions.

Additionally, `click.Choice(...)` provides built-in enum validation with auto-generated error messages. This locked the type/emotion/energy enums at the CLI layer in v1.0, which v2.0 inherited unchanged. The `WeightParamType`, `CooldownParamType`, and `StepsParamType` custom types I wrote in v1.0 were directly reused by the `edit-edge` command.

### 2.2 — The `metadata: dict` Field (Empty in v1.0)

The `BehaviorGraph` dataclass includes a `metadata` field, defaulting to `{}`, that v1.0 never writes to. This was a deliberate extension point. The SDD v1.0 explicitly documented it as "reserved for future extension" because I anticipated that graph-level attributes beyond `name` and `description` would be needed — things like author, version, species, or project tags.

**v2.0 payoff:** Tags are stored in `metadata["tags"]` with zero schema migration. v1.0 JSON files load cleanly in v2.0 because `metadata: {}` gracefully handles the absence of a `tags` key (defaulting to `[]`). This single decision eliminated the need for any data migration script or backward-compatibility shim.

### 2.3 — Isolated `storage.py` Module

All file I/O is encapsulated in `storage.py` (41 lines): `save_graph()`, `load_graph()`, `list_graphs()`, `graph_exists()`. No other module touches the filesystem. The rationale was that the persistence backend is the most likely thing to change (JSON → SQLite, JSON → cloud storage, etc.), and isolating it means such a change affects exactly one file.

**v2.0 payoff:** `storage.py` required **zero changes** in v2.0. Tags, templates, and all new features operate through the existing `BehaviorGraph.to_dict()` / `from_dict()` serialization, which already handles the `metadata` field. The storage layer was completely transparent to v2.0 development.

### 2.4 — Separate `renderer.py` for Output Formatting

All stdout formatting is in `renderer.py`: `render_text()`, `render_mermaid()`, `render_list()`, `render_simulation()`. Business logic in `commands.py` never constructs output strings directly — it calls renderer functions. This separation means that output format changes (adding a `Tags:` line to `show`, adding a `Context:` line to `simulate`) are isolated to one module and don't risk breaking command logic.

**v2.0 payoff:** Adding tags display to `show` was a 3-line conditional in `render_text()`. Adding the context header to `simulate` was a 3-line addition to `render_simulation()`. The new `render_template_list()` function was added without touching any existing function. Business logic in `commands.py` remained structurally unchanged for all existing commands.

### 2.5 — `dataclass` Models with `to_dict()` / `from_dict()`

Using `@dataclass` with explicit serialization methods (rather than raw dicts or ORM models) provides two benefits: (1) fields have default values, so new fields can be added without breaking existing JSON files (the `from_dict` classmethod uses `.get()` with defaults), and (2) the data model is the single source of truth for both in-memory manipulation and persistence.

**v2.0 payoff:** Adding `get_tags()`, `set_tags()`, and `has_tag()` helper methods to `BehaviorGraph` was a 12-line addition. No existing method was modified. The `from_dict` pattern already handles missing keys gracefully, so `metadata.tags` being absent in v1.0 JSON files works automatically.

### 2.6 — `(from_node, to_node)` as Edge Uniqueness Key

v1.0 enforced that no two edges in the same graph can share the same `(from_node, to_node)` pair. This was a deliberate simplification: it means edges can be uniquely identified without an additional `edge_id` field, which keeps the data model lean and the CLI interface simpler (`--from` + `--to` is sufficient to target any edge).

**v2.0 payoff:** `edit-edge` uses `--from` and `--to` to identify the target edge, exactly matching the existing uniqueness constraint. No new identifier system was needed. The `find_edge(from, to)` method already existed in v1.0's `BehaviorGraph` class.

### 2.7 — Free-Text Trigger Strings

Edge triggers in v1.0 are free-text strings (e.g., `"noise_nearby"`, `"hunger > 70"`). This was intentional: I could have forced triggers to be enum-based or structured, but free text allows designers to express triggers naturally while leaving room for future parsing. The SDD v1.0 explicitly listed "compound trigger expressions" as a v2.0 candidate.

**v2.0 payoff:** The `--context` feature in v2.0 parses trigger strings to check for numeric comparison expressions (`hunger > 70`). Because triggers were already free text, this was purely additive — existing triggers like `"noise_nearby"` continue to work unchanged, while new triggers written as `"hunger > 70"` gain conditional evaluation.

### 2.8 — The `stray_cat` Reference Template in SDD v1.0

Section 8 of the v1.0 SDD documented a complete 11-node, 21-edge reference graph as a Mermaid diagram and data table, explicitly labeled as "a v2.0 `template` command candidate." This was a forward-looking design artifact: by defining the template data in the spec before any code existed, I ensured that the template would be consistent with the v1.0 data model and that implementing `template` in v2.0 would be a straightforward data transcription task, not a design task.

**v2.0 payoff:** The `templates.py` module is essentially a programmatic encoding of SDD v1.0 Section 8. No design decisions were needed for template content — only for the template registry pattern and CLI interface.

### 2.9 — `edit-node` in v1.0 Established the "Partial Update" Pattern

Including `edit-node` (which updates only the fields explicitly provided, leaving others unchanged) established a pattern that v2.0 could follow for `edit-edge` and `edit-graph`. The SDD v1.0 Section 9 explicitly documented the absence of `edit-edge` and noted it would "follow the `edit-node` pattern in v2.0."

**v2.0 payoff:** `edit-edge` is structurally identical to `edit-node`: load graph → find target → conditionally update provided fields → save. The pattern was already proven and tested.

### 2.10 — Pinned, Byte-Exact Output Formats with Test Cases

Every command's stdout was specified character-by-character in the SDD, and the 16 test cases validate by exact string comparison (not substring or regex, except for timestamps). This is unusually strict, but it means backward compatibility is binary: either v2.0 produces the exact same output, or it doesn't. There's no ambiguity.

**v2.0 payoff:** The `show` output for graphs without tags is byte-for-byte identical to v1.0 because the `Tags:` line is conditionally omitted. The `simulate` output without `--context` is byte-for-byte identical because the `Context:` header line is conditionally omitted. This conditional-insertion approach was chosen specifically to preserve exact-match compatibility.

### 2.11 — Deferred AI Imports in `ai_engine.py`

The `anthropic` package is imported inside function bodies, not at module top level. This means all non-AI commands work even if `anthropic` isn't installed. The module also checks for `ANTHROPIC_API_KEY` at runtime and provides clear error messages.

**v2.0 payoff:** `ai_engine.py` required **zero changes** in v2.0. The same lazy-import pattern means the new v2.0 commands (`template`, `edit-edge`, `edit-graph`) work without any AI dependencies, just like the v1.0 core commands.


## 3. v2.0 Implementation Details

### 3.1 — Reading and Understanding the v2.0 Requirements

The Agent-generated `requirements_v2.md` was written in PRD (Product Requirements Document) style — it described user-facing behaviors and pain points without specifying implementation details. My process was:

1. **Identify the four distinct feature requests:** `template`, `edit-edge`, `simulate --context`, and tags/`edit-graph`/`list --tag`. The PRD helpfully ordered them by difficulty.
2. **Map each to affected modules:** I traced each requirement through the existing architecture to determine which modules needed changes and which could remain untouched.
3. **Identify the "deliberately vague" parts:** The PRD explicitly noted that context-trigger matching semantics were left to the developer. This was the most significant design decision I needed to make.

### 3.2 — Mapping Requirements to SDD

Each PRD requirement was expanded into precise SDD sections:

| PRD Requirement | SDD Coverage |
|---|---|
| `template` command | Section 2 (CLI spec), Section 5 (errors), Section 8 (template data), `templates.py` module |
| `edit-edge` command | Section 2 (CLI spec), Section 5 (errors), follows `edit-node` pattern |
| `simulate --context` | Section 2 (CLI spec), Section 9 (full design decision with rationale), `simulator.py` extension |
| Tags + `edit-graph` + `list --tag` | Section 2 (CLI spec), Section 3 (data model — `metadata.tags`), Section 5 (errors) |
| Backward compatibility | Section 10 (explicit compatibility table for all 11 v1.0 commands) |

### 3.3 — Non-Obvious Implementation Choices

#### Context Matching Strategy (Most Complex Decision)

The PRD said context should influence edge triggering but left the matching semantics deliberately vague, noting the spectrum from "simple substring match" to "full expression parser." I chose a **two-tier approach**:

- **Tier 1 (Substring key match):** If a trigger string contains a context key as a substring, the edge remains eligible. Edges whose triggers don't mention any context key also remain eligible. This is the "presence-based" check — it never suppresses anything.

- **Tier 2 (Numeric comparison expressions):** If the trigger matches the pattern `key op number` (e.g., `hunger > 70`), and the context provides that key with a numeric value, the expression is evaluated. A false result suppresses the edge.

**Why this specific point on the spectrum:**

1. It's backward compatible: without `--context`, no edges are ever suppressed, and the simulation is identical to v1.0.
2. Existing free-text triggers like `"noise_nearby"` continue to work unchanged.
3. The reference template already uses triggers like `"curiosity > 50"` and `"hunger > 70"`, so numeric comparison is immediately useful without requiring any template redesign.
4. The implementation is ~25 lines in `simulator.py` with a simple regex, not a full parser. It's easy to understand, test, and extend.

**What I explicitly chose NOT to support:** Boolean combinators (`AND`/`OR`), string equality matching (`time_of_day == night`), and nested expressions. These would require a proper parser and are flagged as v3.0 candidates.

#### Tags in `metadata` vs. Top-Level Field

I stored tags as `metadata["tags"]` rather than adding a top-level `tags` field to `BehaviorGraph`. The reason is backward compatibility: the `metadata` dict was explicitly designed as an extension point in v1.0. Adding a top-level field would require updating `from_dict()` with a new parameter, and any v1.0 JSON files missing the field would need the default handled differently. With `metadata.tags`, the existing `metadata=d.get("metadata", {})` in `from_dict()` handles everything — a v1.0 file with `"metadata": {}` loads cleanly, and `get_tags()` returns `[]`.

#### `--tags` Replaces Rather Than Appends

When `edit-graph --tags "urban,final"` is called, it replaces the entire tag list rather than merging with existing tags. This matches the behavior of `edit-node --cues`, which also replaces. A replace-based semantic is simpler for users to reason about ("what you provide is what you get") and avoids the need for `--add-tag` / `--remove-tag` subcommands. If append/remove is needed, it's a clean v3.0 addition.

#### `list --tag` Uses AND Semantics

When multiple `--tag` flags are provided (`list --tag urban --tag draft`), only graphs matching **all** tags are shown. I chose AND over OR because the primary use case is narrowing results for project management (e.g., "show me graphs that are both urban-themed AND still in draft"). OR would return too many results. This decision is documented in the SDD and could be extended with a `--tag-mode` flag in v3.0.

#### Template Registry Pattern in `templates.py`

Rather than hardcoding template data inline in `commands.py`, I created a separate `templates.py` module with a decorator-based registry (`@_register`). Each template is a function that returns a `BehaviorGraph`. The registry tracks metadata (name, description, node/edge counts) for the `--list` subcommand.

This is slightly over-engineered for a single template, but the pattern makes adding future templates trivial: write a new `@_register`-decorated function, and it automatically appears in `--list` output. It also follows the Single Responsibility Principle — template data is pure data, not business logic.

#### `edit-edge` Validation: Require At Least One Update Flag

If a user runs `edit-edge --graph G --from A --to B` without any of `--trigger`, `--weight`, or `--cooldown`, the command fails with exit code 2 and a clear error message. This mirrors the design philosophy of `edit-graph` (which requires at least `--desc` or `--tags`). The rationale is that a no-op edit is always a user mistake, and failing fast is better than silently succeeding.


## 4. Backward Compatibility Implementation Details

### Design Principle: Conditional Insertion, Not Conditional Branching

The core strategy for backward compatibility is **conditional insertion**: v2.0 features produce additional output only when triggered by v2.0-specific inputs. When those inputs are absent, the code paths produce identical results to v1.0.

Concrete examples:

- **`show --format text`**: The `Tags:` line is inserted between `Description:` and `Nodes:` **only if** the graph has non-empty tags. A graph created by v1.0 (or v2.0 `init` without `--tags`) has `metadata.tags = []`, so the line is omitted, producing byte-for-byte identical output.

- **`simulate`**: The `Context:` header line is inserted after the simulation header **only if** `--context` was provided. Without it, the renderer produces the same output as v1.0. The `simulate()` function's new `context` parameter defaults to `None`, and when `None`, no context filtering is applied.

- **`list`**: The `--tag` filter is applied **only when** at least one `--tag` flag is provided. Without flags, `cmd_list()` receives an empty tuple and returns all graphs — identical to v1.0.

- **`init`**: The `--tags` option is purely additive. When omitted, `cmd_init()` receives `tags=None` and creates a graph with `metadata={}` — identical to v1.0.

### No Adapter Pattern Needed

Because v1.0 was designed with explicit extension points (`metadata`, isolated modules, conditional logic), v2.0 did not require any adapter, wrapper, or compatibility shim. Every v1.0 function signature either remained unchanged or had new parameters added with default values that preserve original behavior.

### Files with Zero Changes

Two modules required absolutely no modifications:

- **`storage.py`** (41 lines): Tags live in `metadata`, which was already serialized/deserialized. The storage layer never knew about tags and didn't need to.
- **`ai_engine.py`** (83 lines): AI commands are orthogonal to all v2.0 features. No change was needed.

### Preserving Exit Code Semantics

v1.0 used exit code 1 for runtime errors (graph not found, duplicate node) and exit code 2 for input validation errors (invalid identifier, invalid enum, out-of-range weight). v2.0 new commands follow the same convention:

- `template --name nonexistent` → exit 1 (runtime: template not found)
- `template --as "Bad-Name!"` → exit 2 (validation: invalid identifier)
- `edit-edge` with no update flags → exit 2 (validation: missing required input)
- `--context "badformat"` → exit 2 (validation: invalid format)


## 5. Architectural Evolution Comparison

### Module-Level Comparison

| Module | v1.0 Lines | v2.0 Lines | Delta | Changes |
|---|---|---|---|---|
| `main.py` | 130 | 187 | +57 | Added `template`, `edit-edge`, `edit-graph` commands; `--tags` on `init`, `--tag` on `list`, `--context` on `simulate` |
| `commands.py` | 192 | 264 | +72 | Added `cmd_edit_edge`, `cmd_edit_graph`, `cmd_template_list`, `cmd_template_create`; extended `cmd_init`, `cmd_list`, `cmd_simulate` |
| `graph_model.py` | 115 | 124 | +9 | Added `get_tags()`, `set_tags()`, `has_tag()` to `BehaviorGraph` |
| `storage.py` | 41 | 41 | **0** | No changes |
| `simulator.py` | 70 | 118 | +48 | Added `_is_edge_eligible_by_context()`, extended `simulate()` with `context` param |
| `ai_engine.py` | 83 | 83 | **0** | No changes |
| `renderer.py` | 80 | 93 | +13 | Added conditional `Tags:` line, `Context:` header, `render_template_list()` |
| `templates.py` | — | 88 | +88 (new) | Built-in template data and registry |
| **Total** | **711** | **998** | **+287** | |

### Architectural Diagram Comparison

**v1.0 Architecture:**

```mermaid
graph TD
    A[main.py — CLI Entry] --> B[commands.py]
    B --> C[graph_model.py]
    B --> D[storage.py]
    B --> E[simulator.py]
    B --> F[ai_engine.py]
    B --> G[renderer.py]
    D --> H[(~/.straygraph/graphs/*.json)]
    F --> I[Anthropic API]
```

**v2.0 Architecture:**

```mermaid
graph TD
    A[main.py — CLI Entry] --> B[commands.py]
    B --> C[graph_model.py]
    B --> D[storage.py]
    B --> E[simulator.py]
    B --> F[ai_engine.py]
    B --> G[renderer.py]
    B --> T[templates.py — NEW]
    D --> H[(~/.straygraph/graphs/*.json)]
    F --> I[Anthropic API]

    style T fill:#e1f5fe,stroke:#0288d1
```

### Key Metrics

| Aspect | v1.0 | v2.0 |
|---|---|---|
| CLI Commands | 11 | 15 (+4: `template`, `edit-edge`, `edit-graph`, `template --list`) |
| Python Modules | 7 | 8 (+1: `templates.py`) |
| Storage Backend | JSON files | JSON files (unchanged) |
| CLI Framework | `click` | `click` (unchanged) |
| External Dependencies | `click`, `anthropic` (optional) | `click`, `anthropic` (optional) — unchanged |
| Test Cases | 16 | 28 (+12 for v2.0 features) |
| Simulation Engine | Weight + cooldown | Weight + cooldown + context filtering |
| Data Model Fields | 7 (graph-level) | 7 (graph-level, tags in existing `metadata`) |
| Modules with Zero Changes | — | 2 (`storage.py`, `ai_engine.py`) |


## 6. Environment Requirements and Execution Instructions

### Prerequisites

- **Python 3.10+**
- **`uv`** package manager (recommended) or `pip`

### Installation

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone <repo-url>
cd AIASE2026-HW2
```

### Running v1.0

```bash
cd v1/
uv sync
uv run main.py --help

# Example: create and populate a graph
uv run main.py init --name "my_cat"
uv run main.py add-node --graph my_cat --id sleep --type rest --emotion calm --energy low
uv run main.py add-edge --graph my_cat --from sleep --to sleep --trigger "still_tired" --weight 0.5
uv run main.py show --graph my_cat
uv run main.py simulate --graph my_cat --steps 5 --seed 42
```

### Running v2.0

```bash
cd v2/
uv sync
uv run main.py --help

# v1.0 commands work identically:
uv run main.py init --name "my_cat"
uv run main.py show --graph my_cat

# v2.0 new features:
uv run main.py template --list
uv run main.py template --name stray_cat --as my_stray
uv run main.py show --graph my_stray

uv run main.py edit-edge --graph my_stray --from idle --to sleep --weight 0.8
uv run main.py edit-graph --graph my_stray --tags "urban,draft" --desc "My custom stray"

uv run main.py list --tag draft

uv run main.py simulate --graph my_stray --steps 10 --seed 42 \
  --context "hunger=80" --context "time_of_day=night"
```

### Running Tests

```bash
cd v2/
bash test.sh
# Expected: 28 passed, 0 failed — ALL TESTS PASSED
```

### Data Migration

**No migration required.** v1.0 JSON files are fully compatible with v2.0. The `metadata.tags` field is read with a default of `[]` if absent. Simply point v2.0 at the same `~/.straygraph/graphs/` directory and all existing graphs load correctly.


## 7. Known Limitations and Future Improvements

### Current Limitations

1. **No string equality matching for context values.** The `--context` system supports numeric comparisons (`hunger > 70`) but not string equality (`time_of_day == night`). Triggers containing context keys are detected by substring presence, which is imprecise — e.g., a context key `time` would match a trigger `timeout`.

2. **No boolean combinators in triggers.** A trigger can express `hunger > 70` but not `hunger > 70 AND time_of_day == night`. Each trigger is evaluated independently.

3. **Single-template system.** Only `stray_cat` is available. Users cannot save their own graphs as templates or load templates from external files.

4. **No `undo` / history.** All edits are immediately persisted to JSON. There's no way to revert a change without manually editing the JSON file.

5. **Tag search is AND-only.** `list --tag a --tag b` requires both tags. There's no OR mode or exclusion (`--exclude-tag`).

6. **No multi-graph simulation.** Simulation runs on a single graph. Cross-graph interactions (two cats meeting) are not supported.

7. **No export formats beyond JSON.** Graphs cannot be exported to YAML, CSV, or graph interchange formats like GraphML.

### v3.0 Design Directions

If I were designing v3.0, I would focus on:

- **Trigger DSL:** A proper expression parser supporting `hunger > 70 AND (time_of_day == night OR noise_nearby)`. This would use a recursive descent parser in a new `trigger_parser.py` module, keeping the trigger field as a string in the data model for backward compatibility.

- **User-defined templates:** A `template --save --graph my_cat --as my_template` command that saves graphs to `~/.straygraph/templates/`. The registry pattern in `templates.py` would be extended to discover templates from both built-in data and the user directory.

- **SQLite backend:** Replace JSON files with a SQLite database in `storage.py`. The module isolation from v1.0 means this is a single-file change. JSON import/export commands (`import --file`, `export --file`) would preserve human-readable access.

- **`rich`-based TUI output:** A `--format rich` option on `show` and `simulate` that renders colored, interactive output using the `rich` library. The `renderer.py` module would gain new functions without changing existing ones.

- **Multi-graph simulation:** A `simulate-multi --graphs cat1,cat2 --steps 20` command that runs concurrent simulations with interaction events (e.g., `cat1.alert` triggers `cat2.flee`). This would require a new `multi_simulator.py` module.

- **Graph versioning:** Track edit history using `metadata["version"]` and `metadata["history"]`, enabling `undo` and `diff` commands. The `metadata` extension point was designed exactly for this kind of use case.