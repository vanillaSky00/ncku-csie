# SDD v2.0 — Stray Graph

## 1. Project Overview

- **Program Name:** Stray Graph
- **Version:** v2.0
- **Elevator Pitch:** A node-based CLI tool for authoring, visualizing, and AI-critiquing animal NPC behavior graphs — now with built-in templates, environment-aware simulation, graph tagging, and in-place edge editing for a faster creative workflow.
- **Target Users:** Game designers, narrative designers, and indie developers building animal-centric games (e.g., Stray-like first-person animal worlds) who need to design believable non-verbal NPC behavior without writing code.
- **Core Value:** Bridges the gap between behavior tree theory and the creative, emotionally-driven process of designing animal characters that *feel* alive — by making behavior authoring visual, graph-based, and AI-assisted. v2.0 reduces friction in the authoring loop (templates, edit-edge), adds environmental context to simulation, and supports project-scale organization (tags, filtering).

### What's New in v2.0

| Feature | Description |
|---|---|
| `template` command | Initialize graphs from built-in behavior templates (e.g., `stray_cat`) instead of from scratch |
| `edit-edge` command | Modify edge properties (trigger, weight, cooldown) in place without remove + re-add |
| `edit-graph` command | Modify graph-level metadata: description and tags |
| `simulate --context` | Inject environment variables (key=value) to influence which edges fire during simulation |
| Tags & `list --tag` | Tag graphs for project organization; filter `list` output by tag |

---

## 2. CLI Interface Specification

The program entry point is `v2/main.py`. All commands are invoked as:

```bash
uv run main.py <command> [options]
```

### Command Table

#### v1.0 Commands (Unchanged — Frozen Interface)

| Command | Arguments | Description | Example |
|---|---|---|---|
| `init` | `--name TEXT` (required) `[--tags TEXT]` | Create a new empty behavior graph and persist it as JSON. v2.0 adds optional `--tags`. | `uv run main.py init --name "alley_cat" --tags "urban,draft"` |
| `add-node` | `--graph TEXT --id TEXT --type TYPE [--emotion EMOTION] [--energy ENERGY] [--desc TEXT] [--cues TEXT]` | Add a behavior node to an existing graph | `uv run main.py add-node --graph alley_cat --id sleep --type rest --emotion calm --energy low --desc "Curls up in a sunbeam" --cues "eyes_closed,tail_wrapped,slow_breathing"` |
| `add-edge` | `--graph TEXT --from TEXT --to TEXT --trigger TEXT [--weight FLOAT] [--cooldown INT]` | Add a trigger edge between two existing nodes | `uv run main.py add-edge --graph alley_cat --from sleep --to explore --trigger "noise_nearby" --weight 0.8` |
| `remove-node` | `--graph TEXT --id TEXT` | Remove a node and all edges connected to it | `uv run main.py remove-node --graph alley_cat --id sleep` |
| `remove-edge` | `--graph TEXT --from TEXT --to TEXT` | Remove a specific directed edge | `uv run main.py remove-edge --graph alley_cat --from sleep --to explore` |
| `edit-node` | `--graph TEXT --id TEXT [--type TYPE] [--emotion EMOTION] [--energy ENERGY] [--desc TEXT] [--cues TEXT]` | Update one or more fields on an existing node. Only provided fields are changed. | `uv run main.py edit-node --graph alley_cat --id sleep --cues "eyes_closed,purring"` |
| `show` | `--graph TEXT [--format {text,mermaid}]` | Display graph contents. Default format: `text`. v2.0 adds tags display. | `uv run main.py show --graph alley_cat --format mermaid` |
| `list` | `[--tag TEXT]` | List all saved behavior graphs. v2.0 adds optional tag filtering. | `uv run main.py list --tag draft` |
| `simulate` | `--graph TEXT [--steps INT] [--seed INT] [--context KEY=VALUE]...` | Run a weighted random-walk simulation. v2.0 adds optional `--context`. Default steps: `10` | `uv run main.py simulate --graph alley_cat --steps 15 --context "time_of_day=night" --context "hunger=80"` |
| `critique` | `--graph TEXT` | AI-powered design analysis (requires `ANTHROPIC_API_KEY`) | `uv run main.py critique --graph alley_cat` |
| `suggest` | `--graph TEXT [--focus TEXT]` | AI-powered suggestions (requires `ANTHROPIC_API_KEY`) | `uv run main.py suggest --graph alley_cat --focus "fear_responses"` |

#### v2.0 New Commands

| Command | Arguments | Description | Example |
|---|---|---|---|
| `template` | `--name TEXT --as TEXT` | Create a new graph from a built-in template | `uv run main.py template --name stray_cat --as my_cat` |
| `template` | `--list` | List all available template names | `uv run main.py template --list` |
| `edit-edge` | `--graph TEXT --from TEXT --to TEXT [--trigger TEXT] [--weight FLOAT] [--cooldown INT]` | Update one or more fields on an existing edge. Only provided fields are changed. | `uv run main.py edit-edge --graph alley_cat --from sleep --to explore --weight 0.3` |
| `edit-graph` | `--graph TEXT [--desc TEXT] [--tags TEXT]` | Update graph-level description and/or tags | `uv run main.py edit-graph --graph alley_cat --desc "Urban alley cat" --tags "urban,final"` |

### Argument Constraints

#### Retained from v1.0 (Frozen)

**`--type` (BehaviorNode type):**  `rest` | `explore` | `social` | `survival` | `play` | `idle`

**`--emotion` (optional):**  `calm` | `curious` | `fearful` | `playful` | `aggressive` | `content` | `focused`

**`--energy` (optional):**  `low` | `medium` | `high`

**`--format` for `show`:**  `text` | `mermaid`  (default: `text`)

**`--cues`:** Comma-separated string of visible cue identifiers. Parsed into a `list[str]` by splitting on `,`.

**`--weight`:** Float in range `[0.0, 1.0]`. Values outside this range produce exit code 2 with: `Error: Weight must be between 0.0 and 1.0.`

**`--cooldown`:** Non-negative integer (≥ 0). Negative values produce exit code 2 with: `Error: Cooldown must be a non-negative integer.`

**`--steps`:** Positive integer (≥ 1). Zero or negative values produce exit code 2 with: `Error: Steps must be a positive integer.`

#### New in v2.0

**`--tags`:** Comma-separated string of tag identifiers (free text, no spaces around commas). Example: `"urban,draft,aggressive_profile"`. Parsed into a `list[str]` by splitting on `,` and stripping whitespace. Tags are stored in `metadata.tags`. When used with `edit-graph`, the new value **replaces** the entire tag list (not appended).

**`--context` (for `simulate`):** Accepts `key=value` pairs. May be specified multiple times. Keys and values are free text strings. Values that look numeric (integer or float) are parsed as numbers for comparison purposes. Example: `--context "hunger=80" --context "time_of_day=night"`.

**`--name` (for `template`):** The name of a built-in template. Must be one of the registered template names. Invalid names produce exit code 1 with: `Error: Template '<name>' not found. Use 'uv run main.py template --list' to see available templates.`

**`--as` (for `template`):** The name for the new graph. Must match the identifier regex `^[a-z0-9_]+$`. If a graph with this name already exists, the command produces exit code 1 with: `Error: Graph '<name>' already exists. Choose a different name or remove it first.`

#### Identifier Constraints (Unchanged)

The `--name` argument (on `init`, and `--as` on `template`) and `--id` argument (on `add-node`, `edit-node`, `remove-node`) must match the regex `^[a-z0-9_]+$`. If the value is invalid, the program prints to stderr:

```
Error: '<value>' is not a valid identifier. Use only lowercase letters, digits, and underscores.
```

Exit code 2.

### Ordering Rules (Unchanged)

- **`list` command:** Graphs are sorted by filename ascending (alphabetical by graph name).
- **`show` command:** Nodes are displayed in insertion order. Edges are displayed in insertion order.
- **`show --format mermaid`:** The initial transition `[*] -->` points to the first node in insertion order. Edges follow insertion order.
- **`simulate` command:** Step 1 starts at the first node in insertion order.

### Exact Output Formats

#### `init` (Unchanged)

```
Created behavior graph: <n>
```

#### `add-node` (Unchanged)

```
Added node [<id>] to graph '<graph>'
```

#### `add-edge` (Unchanged)

```
Added edge: <from> --[<trigger>]--> <to>
```

#### `edit-node` (Unchanged)

```
Updated node [<id>] in graph '<graph>'
```

#### `remove-node` (Unchanged)

```
Removed node [<id>] and <N> connected edge(s) from graph '<graph>'
```

#### `remove-edge` (Unchanged)

```
Removed edge: <from> --[<trigger>]--> <to>
```

#### `edit-edge` (New in v2.0)

```
Updated edge: <from> --[<trigger>]--> <to> in graph '<graph>'
```

Where `<trigger>` is the trigger value **after** the edit (whether changed or unchanged).

#### `edit-graph` (New in v2.0)

```
Updated graph '<graph>'
```

#### `template --list` (New in v2.0)

```
Available templates:
  stray_cat    11 nodes, 21 edges    A standard stray cat behavior graph
```

One template per line, indented by two spaces. Each line shows: name, node count, edge count, and a short description.

#### `template --name ... --as ...` (New in v2.0)

```
Created graph '<as>' from template '<name>'
```

#### `list` (Extended in v2.0)

When called without `--tag`, output is **identical** to v1.0:

```
<n>    <N> nodes, <M> edges    (updated: <YYYY-MM-DD HH:MM>)
```

When called with `--tag`, only graphs containing **all** specified tags are shown (AND semantics). If no graphs match, prints exactly `No graphs found.` and exits 0.

Multiple `--tag` flags may be provided:
```bash
uv run main.py list --tag urban --tag draft
```

#### `show --format text` (Extended in v2.0)

The text output is identical to v1.0, with one addition: if the graph has tags, a `Tags:` line is displayed after `Description:`:

```
Graph: <n>
Description: <description or "(none)">
Tags: <comma-separated tags>          ← Only present if graph has tags
Nodes: <count>    Edges: <count>

Nodes:
  [<id>] type=<type> emotion=<emotion or "-"> energy=<energy or "-">
         desc: <description or "(none)">
         cues: <comma-separated visible_cues or "(none)">

Edges:
  <from> --[<trigger>]--> <to>    weight=<weight> cooldown=<cooldown>
```

If the graph has tags, a `Tags:` line appears between `Description:` and `Nodes:`. If the graph has no tags, the line is omitted entirely, producing output identical to v1.0.

If the graph has no tags (empty list or no `metadata.tags`), the `Tags:` line is **omitted entirely**. This preserves byte-for-byte compatibility with v1.0 `show` output for graphs without tags.

#### `show --format mermaid` (Unchanged)

```
stateDiagram-v2
    [*] --> <first_node_id>
    <from> --> <to> : <trigger>
    ...
```

#### `simulate` (Extended in v2.0)

When called **without** `--context`, the output is identical to v1.0:

```
Simulation of '<graph>' (<N> steps, seed=<seed or "random">):
  Step 1:  [<node_id>] <description or node_id>
  Step 2:  [<node_id>] <description or node_id>  <-- via "<trigger>"
```

When called **with** `--context`, the header includes a context summary line:

```
Simulation of '<graph>' (<N> steps, seed=<seed or "random">):
Context: time_of_day=night, hunger=80
  Step 1:  [<node_id>] <description or node_id>
  Step 2:  [<node_id>] <description or node_id>  <-- via "<trigger>"
```

Context entries are listed in the order they were provided on the command line, formatted as `key=value` pairs separated by `, `.

#### `critique` (Unchanged)

```
=== AI Critique for '<graph>' ===

<Claude API response text>
```

#### `suggest` (Unchanged)

```
=== AI Suggestions for '<graph>' ===

<Claude API response text>
```

---

## 3. Data Model

### BehaviorGraph

| Field | Type | Description | Required |
|---|---|---|---|
| name | str | Unique graph identifier. Must match `^[a-z0-9_]+$`. | Yes |
| description | str | Free-text description of the graph | No (default: empty string) |
| created_at | str | ISO 8601 creation timestamp (e.g., `2026-03-18T10:00:00`) | Yes |
| updated_at | str | ISO 8601 last-modification timestamp | Yes |
| nodes | list[BehaviorNode] | All behavior nodes. Order is stable (insertion order). | Yes |
| edges | list[BehaviorEdge] | All trigger edges. Order is stable (insertion order). | Yes |
| metadata | dict | Extension point. **v2.0 uses `metadata.tags` (list[str]).** v1.0 graphs with `metadata: {}` are handled gracefully — treated as having no tags. | No |

### BehaviorNode (Unchanged)

| Field | Type | Description | Required |
|---|---|---|---|
| id | str | Unique node ID within the graph. Must match `^[a-z0-9_]+$`. | Yes |
| type | str | One of: `rest`, `explore`, `social`, `survival`, `play`, `idle` | Yes |
| emotion | str | One of: `calm`, `curious`, `fearful`, `playful`, `aggressive`, `content`, `focused` | No (default: empty string) |
| energy | str | One of: `low`, `medium`, `high` | No (default: empty string) |
| description | str | Natural-language description of the behavior | No (default: empty string) |
| visible_cues | list[str] | Observable body-language cues | No (default: empty list) |

### BehaviorEdge (Unchanged)

| Field | Type | Description | Required |
|---|---|---|---|
| from_node | str | Source node ID (must exist in graph) | Yes |
| to_node | str | Target node ID (must exist in graph) | Yes |
| trigger | str | Trigger condition string (free text, e.g., `noise_nearby`, `hunger > 70`) | Yes |
| weight | float | Transition probability weight, range `[0.0, 1.0]` | No (default: `1.0`) |
| cooldown | int | Minimum simulation steps before this edge can fire again, `>= 0` | No (default: `0`) |

### Uniqueness Constraints (Unchanged)

- No two nodes in the same graph may share an `id`.
- No two edges in the same graph may share the same `(from_node, to_node)` pair.

### Storage Format (Extended)

Each graph is persisted as a single JSON file at `~/.straygraph/graphs/<n>.json`. The JSON structure mirrors the data model exactly. Lists preserve insertion order.

v2.0 extension: the `metadata` field may now contain a `tags` key:

```json
{
  "name": "alley_cat",
  "description": "A cautious alley cat",
  "created_at": "2026-03-18T10:00:00",
  "updated_at": "2026-03-20T14:30:00",
  "metadata": {
    "tags": ["urban", "draft"]
  },
  "nodes": [ ... ],
  "edges": [ ... ]
}
```

**Backward compatibility:** If `metadata` is `{}` or does not contain `tags`, the graph is treated as having an empty tag list. No migration is required — v1.0 JSON files are loaded as-is by v2.0.

---

## 4. Module Design

### System Architecture Diagram

```mermaid
graph TD
    A[main.py — CLI Entry Point] --> B[commands.py — Command Handlers]
    B --> C[graph_model.py — Data Classes & Validation]
    B --> D[storage.py — JSON Persistence]
    B --> E[simulator.py — Random Walk Engine]
    B --> F[ai_engine.py — Claude API Wrapper]
    B --> G[renderer.py — Output Formatting]
    B --> T[templates.py — Built-in Templates]
    D --> H[(~/.straygraph/graphs/*.json)]
    F --> I[Anthropic API]

    style T fill:#e1f5fe,stroke:#0288d1
```

### Core Simulation Flow (Sequence Diagram — Most Complex v2.0 Feature)

```mermaid
sequenceDiagram
    participant User
    participant CLI as main.py
    participant Cmd as commands.py
    participant Sim as simulator.py
    participant Ren as renderer.py

    User->>CLI: simulate --graph G --steps 5 --context "hunger=80" --context "time_of_day=night"
    CLI->>CLI: Parse --context flags into dict
    CLI->>Cmd: cmd_simulate(G, 5, seed, context)
    Cmd->>Cmd: _load_or_die(G)
    Cmd->>Sim: simulate(graph, 5, seed, context)
    
    loop Each step (2..N)
        Sim->>Sim: Find outgoing edges from current node
        Sim->>Sim: Filter by cooldown eligibility
        Sim->>Sim: Filter by context matching
        Note over Sim: Edge trigger "hunger > 70"<br/>matches context hunger=80<br/>→ edge is eligible
        Sim->>Sim: Weighted random choice among eligible edges
        Sim->>Sim: Update cooldowns, move to target node
    end
    
    Sim-->>Cmd: list[SimStep]
    Cmd->>Ren: render_simulation(steps, name, N, seed, context)
    Ren-->>Cmd: Formatted output string with context header
    Cmd-->>User: Print simulation output
```

### Module Responsibilities

| Module | v1.0 Lines | v2.0 Lines (Est.) | Changes in v2.0 |
|---|---|---|---|
| `main.py` | ~90 | ~120 | Add `template`, `edit-edge`, `edit-graph` commands; add `--tags` to `init`, `--tag` to `list`, `--context` to `simulate` |
| `commands.py` | ~130 | ~190 | Add `cmd_template`, `cmd_template_list`, `cmd_edit_edge`, `cmd_edit_graph`; extend `cmd_init` for tags, `cmd_simulate` for context |
| `graph_model.py` | ~70 | ~80 | Add tag helper methods (`get_tags`, `set_tags`, `has_tag`) to `BehaviorGraph` |
| `storage.py` | ~40 | ~40 | No changes (tags stored in existing `metadata` dict) |
| `simulator.py` | ~50 | ~90 | Add context-based edge filtering with `_match_context()` |
| `ai_engine.py` | ~50 | ~50 | No changes |
| `renderer.py` | ~60 | ~80 | Add `render_template_list()`; extend `render_text()` for tags display; extend `render_simulation()` for context header |
| `templates.py` | — | ~80 | **New module.** Defines built-in templates as data (node/edge lists). Provides `get_template(name)` and `list_templates()`. |
| **Total** | **~490** | **~730** | |

### Dependency Strategy (Unchanged)

Same as v1.0. No new external dependencies are added in v2.0. The `templates.py` module uses only built-in Python data structures.

---

## 5. Error Handling

### v1.0 Error Table (Frozen — All entries unchanged)

| Scenario | Error Message (stderr) | Exit Code |
|---|---|---|
| `--name` or `--id` does not match `^[a-z0-9_]+$` | `Error: '<value>' is not a valid identifier. Use only lowercase letters, digits, and underscores.` | 2 |
| `--graph` refers to nonexistent graph | `Error: Graph '<n>' not found. Use 'uv run main.py list' to see available graphs.` | 1 |
| `add-node` with duplicate node ID | `Error: Node '<id>' already exists in graph '<graph>'.` | 1 |
| `add-edge` where `--from` or `--to` node does not exist | `Error: Node '<id>' not found in graph '<graph>'. Add it first with 'add-node'.` | 1 |
| `add-edge` with duplicate `(from, to)` pair | `Error: Edge from '<from>' to '<to>' already exists in graph '<graph>'.` | 1 |
| `edit-node` target ID does not exist | `Error: Node '<id>' not found in graph '<graph>'.` | 1 |
| `remove-node` target does not exist | `Error: Node '<id>' not found in graph '<graph>'.` | 1 |
| `remove-edge` target does not exist | `Error: Edge from '<from>' to '<to>' not found in graph '<graph>'.` | 1 |
| `--type`, `--emotion`, `--energy`, `--format` not in enum | Click-generated: `Error: Invalid value for '--<param>': '<val>' is not one of ...` | 2 |
| `--weight` outside `[0.0, 1.0]` | `Error: Weight must be between 0.0 and 1.0.` | 2 |
| `--steps` < 1 | `Error: Steps must be a positive integer.` | 2 |
| `--cooldown` < 0 | `Error: Cooldown must be a non-negative integer.` | 2 |
| Required argument missing | Click-generated usage hint | 2 |
| JSON file corrupted | `Error: Failed to parse graph file '<path>'. File may be corrupted.` | 1 |
| `ANTHROPIC_API_KEY` not set (critique/suggest) | `Error: ANTHROPIC_API_KEY not set. The '<cmd>' command requires an API key.\nSet it with: export ANTHROPIC_API_KEY=sk-ant-...\nAll other commands work without an API key.` | 1 |
| `anthropic` not installed (critique/suggest) | `Error: The 'anthropic' package is not installed. Install it with: uv add anthropic\nAll other commands work without it.` | 1 |
| Claude API call fails | `Error: AI service unavailable. Try again later.` | 1 |
| `simulate` on graph with zero nodes | `Error: Graph '<graph>' has no nodes. Add some first.` | 1 |

### v2.0 New Error Table

| Scenario | Error Message (stderr) | Exit Code |
|---|---|---|
| `template --name` with unknown template name | `Error: Template '<name>' not found. Use 'uv run main.py template --list' to see available templates.` | 1 |
| `template --as` with existing graph name | `Error: Graph '<name>' already exists. Choose a different name or remove it first.` | 1 |
| `template --as` with invalid identifier | `Error: '<value>' is not a valid identifier. Use only lowercase letters, digits, and underscores.` | 2 |
| `edit-edge` target `(from, to)` does not exist | `Error: Edge from '<from>' to '<to>' not found in graph '<graph>'.` | 1 |
| `edit-edge` with no update flags provided | `Error: No fields to update. Provide at least one of --trigger, --weight, or --cooldown.` | 2 |
| `edit-graph` with no update flags provided | `Error: No fields to update. Provide at least one of --desc or --tags.` | 2 |
| `--context` with invalid format (no `=`) | `Error: Invalid context format '<value>'. Use key=value format.` | 2 |

---

## 6. Test Cases

All tests assume a clean state (no pre-existing graphs in `~/.straygraph/graphs/`). Tests are sequential — each builds on the state left by prior tests. All commands are run from the `v2/` directory.

### v1.0 Backward Compatibility Tests (TC1–TC16 — Must All Pass)

These tests are **identical** to the v1.0 test suite. v2.0 must produce byte-for-byte identical output for all of them.

| # | Input Command | Exact Expected Output | Pass Condition |
|---|---|---|---|
| 1 | `uv run main.py init --name "test_cat"` | stdout: `Created behavior graph: test_cat` | Exact stdout match, exit code 0, `~/.straygraph/graphs/test_cat.json` exists |
| 2 | `uv run main.py add-node --graph test_cat --id sleep --type rest --emotion calm --energy low --desc "Napping in sunbeam" --cues "eyes_closed,tail_wrapped,slow_breathing"` | stdout: `Added node [sleep] to graph 'test_cat'` | Exact stdout match, exit code 0 |
| 3 | `uv run main.py add-node --graph test_cat --id explore --type explore --emotion curious --energy medium --desc "Roaming the alley" --cues "ears_forward,tail_up"` | stdout: `Added node [explore] to graph 'test_cat'` | Exact stdout match, exit code 0 |
| 4 | `uv run main.py add-node --graph test_cat --id alert --type survival --emotion fearful --energy high --desc "Ears up, scanning"` | stdout: `Added node [alert] to graph 'test_cat'` | Exact stdout match, exit code 0 |
| 5 | `uv run main.py add-edge --graph test_cat --from sleep --to explore --trigger "noise_nearby" --weight 0.8` | stdout: `Added edge: sleep --[noise_nearby]--> explore` | Exact stdout match, exit code 0 |
| 6 | `uv run main.py add-edge --graph test_cat --from explore --to alert --trigger "danger_detected" --weight 0.6` | stdout: `Added edge: explore --[danger_detected]--> alert` | Exact stdout match, exit code 0 |
| 7 | `uv run main.py list` | stdout: `test_cat    3 nodes, 2 edges    (updated: <YYYY-MM-DD HH:MM>)` | Regex match for datetime, single line, exit code 0 |
| 8 | `uv run main.py show --graph test_cat` | stdout (exact): `Graph: test_cat\nDescription: (none)\nNodes: 3    Edges: 2\n\nNodes:\n  [sleep] type=rest emotion=calm energy=low\n          desc: Napping in sunbeam\n          cues: eyes_closed, tail_wrapped, slow_breathing\n  [explore] type=explore emotion=curious energy=medium\n            desc: Roaming the alley\n            cues: ears_forward, tail_up\n  [alert] type=survival emotion=fearful energy=high\n          desc: Ears up, scanning\n          cues: (none)\n\nEdges:\n  sleep --[noise_nearby]--> explore    weight=0.8 cooldown=0\n  explore --[danger_detected]--> alert    weight=0.6 cooldown=0` | Exact stdout match, exit code 0 |
| 9 | `uv run main.py show --graph test_cat --format mermaid` | stdout (exact): `stateDiagram-v2\n    [*] --> sleep\n    sleep --> explore : noise_nearby\n    explore --> alert : danger_detected` | Exact stdout match, exit code 0 |
| 10 | `uv run main.py simulate --graph test_cat --steps 3 --seed 42` | stdout: `Simulation of 'test_cat' (3 steps, seed=42):\n  Step 1:  [sleep] Napping in sunbeam\n  Step 2:  [explore] Roaming the alley  <-- via "noise_nearby"\n  Step 3:  [alert] Ears up, scanning  <-- via "danger_detected"` | Exact stdout match, exit code 0 |
| 11 | `uv run main.py edit-node --graph test_cat --id sleep --cues "eyes_closed,purring"` | stdout: `Updated node [sleep] in graph 'test_cat'` | Exact stdout match, exit code 0 |
| 12 | `uv run main.py remove-node --graph test_cat --id alert` | stdout: `Removed node [alert] and 1 connected edge(s) from graph 'test_cat'` | Exact stdout match, exit code 0 |
| 13 | `uv run main.py add-node --graph test_cat --id sleep --type rest` | stderr: `Error: Node 'sleep' already exists in graph 'test_cat'.` | Exact stderr match, exit code 1 |
| 14 | `uv run main.py show --graph nonexistent` | stderr: `Error: Graph 'nonexistent' not found. Use 'uv run main.py list' to see available graphs.` | Exact stderr match, exit code 1 |
| 15 | `uv run main.py add-node --graph test_cat --id flee --type invalid_type` | stderr contains: `Invalid value for '--type'` | stderr contains `Invalid value`, exit code 2 |
| 16 | `uv run main.py init --name "Bad-Name!"` | stderr: `Error: 'Bad-Name!' is not a valid identifier. Use only lowercase letters, digits, and underscores.` | Exact stderr match, exit code 2 |

### v2.0 New Feature Tests (TC17–TC28)

These tests continue from the state after TC12 (test_cat has 2 nodes: sleep, explore; 1 edge: sleep→explore).

| # | Input Command | Exact Expected Output | Pass Condition |
|---|---|---|---|
| 17 | `uv run main.py template --list` | stdout: `Available templates:\n  stray_cat    11 nodes, 21 edges    A standard stray cat behavior graph` | stdout contains `stray_cat`, exit code 0 |
| 18 | `uv run main.py template --name stray_cat --as my_stray` | stdout: `Created graph 'my_stray' from template 'stray_cat'` | Exact stdout match, exit code 0, `~/.straygraph/graphs/my_stray.json` exists |
| 19 | `uv run main.py show --graph my_stray` | stdout shows 11 nodes, 21 edges | `Nodes: 11    Edges: 21` in output, exit code 0 |
| 20 | `uv run main.py template --name stray_cat --as my_stray` | stderr: `Error: Graph 'my_stray' already exists. Choose a different name or remove it first.` | Exact stderr match, exit code 1 |
| 21 | `uv run main.py template --name nonexistent_template --as test2` | stderr: `Error: Template 'nonexistent_template' not found. Use 'uv run main.py template --list' to see available templates.` | Exact stderr match, exit code 1 |
| 22 | `uv run main.py add-edge --graph test_cat --from explore --to sleep --trigger "tired" --weight 0.5 --cooldown 2` | stdout: `Added edge: explore --[tired]--> sleep` | Exact stdout match, exit code 0 |
| 23 | `uv run main.py edit-edge --graph test_cat --from sleep --to explore --weight 0.3` | stdout: `Updated edge: sleep --[noise_nearby]--> explore in graph 'test_cat'` | Exact stdout match, exit code 0 |
| 24 | `uv run main.py show --graph test_cat` | The edge sleep→explore now shows `weight=0.3`, trigger and cooldown unchanged | `weight=0.3 cooldown=0` for the sleep→explore edge, exit code 0 |
| 25 | `uv run main.py edit-graph --graph test_cat --tags "urban,draft" --desc "A test alley cat"` | stdout: `Updated graph 'test_cat'` | Exact stdout match, exit code 0 |
| 26 | `uv run main.py show --graph test_cat` | stdout contains `Tags: urban, draft` and `Description: A test alley cat` | Tags line present (because tags exist), description updated, exit code 0 |
| 27 | `uv run main.py list --tag draft` | stdout contains `test_cat` but **not** `my_stray` | Only tagged graph shown, exit code 0 |
| 28 | `uv run main.py simulate --graph test_cat --steps 4 --seed 42 --context "noise=loud"` | stdout header includes `Context: noise=loud` | Context line present in output, exit code 0 |

---

## 7. AI Feature Specification (Unchanged)

### Dependency Isolation

The `critique` and `suggest` commands are the **only** commands that require network access and the `anthropic` Python package. They are fully optional enhancements. The program's core functionality works completely offline with zero external dependencies beyond `click`.

The `anthropic` import is **deferred** — it happens inside `ai_engine.py` function bodies, not at module top level.

### `critique` — Behavior Graph Design Critique (Unchanged)

**System Prompt:** Same as v1.0.

**Model:** `claude-sonnet-4-6`, max_tokens: `500`.

### `suggest` — AI Suggestion Engine (Unchanged)

**System Prompt:** Same as v1.0.

**Model:** `claude-sonnet-4-6`, max_tokens: `500`.

---

## 8. Built-in Templates

### `stray_cat` Template

This is the reference template from v1.0 SDD Section 8, now programmatically loadable via the `template` command. It defines a standard stray cat behavior graph with 11 nodes and 21 edges.

#### Nodes

| ID | Type | Emotion | Energy | Description | Visible Cues |
|---|---|---|---|---|---|
| idle | idle | content | medium | Relaxed state, looking around casually | |
| sleep | rest | calm | low | Curled up resting, recovering energy | |
| explore | explore | curious | medium | Roaming and sniffing the environment | |
| hunt | survival | focused | high | Tracking and ambushing prey | |
| eat | survival | content | medium | Eating | |
| alert | survival | fearful | high | Ears up, body tense, scanning for threat | |
| flee | survival | fearful | high | Sprinting away from confirmed danger | |
| hide | rest | fearful | low | Hiding behind cover, waiting until safe | |
| investigate | explore | curious | medium | Cautiously approaching an unknown stimulus | |
| play | play | playful | high | Interacting with an object (batting, chasing) | |
| social | social | curious | medium | Interacting with a friendly entity | |

#### Edges

| From | To | Trigger | Weight | Cooldown |
|---|---|---|---|---|
| idle | sleep | energy_low | 1.0 | 0 |
| idle | explore | curiosity > 50 | 1.0 | 0 |
| idle | hunt | hunger > 70 | 1.0 | 0 |
| sleep | idle | rested | 1.0 | 0 |
| sleep | alert | loud_noise | 1.0 | 0 |
| explore | idle | tired | 1.0 | 0 |
| explore | alert | danger_detected | 1.0 | 0 |
| explore | play | found_object | 1.0 | 0 |
| hunt | eat | caught_prey | 1.0 | 0 |
| hunt | idle | failed_hunt | 1.0 | 0 |
| eat | idle | full | 1.0 | 0 |
| alert | flee | threat_confirmed | 1.0 | 0 |
| alert | idle | false_alarm | 1.0 | 0 |
| alert | investigate | curiosity > threat | 1.0 | 0 |
| flee | hide | reached_cover | 1.0 | 0 |
| hide | idle | safe_timeout | 1.0 | 0 |
| investigate | idle | nothing_found | 1.0 | 0 |
| investigate | social | friendly_entity | 1.0 | 0 |
| play | idle | bored | 1.0 | 0 |
| social | idle | interaction_complete | 1.0 | 0 |
| social | flee | entity_hostile | 1.0 | 0 |

> **Note:** The v1.0 Mermaid diagram contains exactly 21 arrows (transitions). The template data follows the Mermaid diagram exactly: 21 edges.

### Template Data Organization

Template data is defined in `templates.py` as Python data structures (lists of dicts). Each template is a function that returns a `BehaviorGraph` object with the specified nodes and edges. The `name` and timestamps are set at creation time based on the `--as` argument.

---

## 9. Environment Context Simulation (New in v2.0)

### Design Decision: Context Matching Strategy

The `--context` flag introduces environment state into the simulation. The key design question is: how does a context `key=value` interact with an edge's `trigger` string?

**Chosen approach: Substring key matching + numeric comparison expressions.**

This is a two-tier strategy that balances simplicity with expressiveness:

#### Tier 1 — Substring Key Match (Simple)

If a trigger string **contains** a context key as a substring, the edge is **boosted** (remains eligible). If a trigger string does **not** contain any context key, it remains eligible with its default weight — context does not suppress unrelated edges.

Example:
- Context: `time_of_day=night`
- Trigger `"noise_nearby"` → does not contain key `time_of_day` → eligible (unchanged)
- Trigger `"time_of_day_shift"` → contains key `time_of_day` → eligible (boosted)

#### Tier 2 — Numeric Comparison Expressions

If the trigger string matches the pattern `<key> <op> <number>` (where `<op>` is one of `>`, `<`, `>=`, `<=`, `==`, `!=`) **and** the corresponding context key exists with a numeric value, the expression is evaluated:

- If the expression evaluates to **true**, the edge is **eligible**.
- If the expression evaluates to **false**, the edge is **suppressed** (excluded from the eligible set for this step).

Example:
- Context: `hunger=80`
- Trigger `"hunger > 70"` → parsed as comparison → `80 > 70` → true → eligible
- Trigger `"hunger > 90"` → parsed as comparison → `80 > 90` → false → suppressed

#### Fallback Behavior

- If no `--context` is provided, simulation behavior is **identical** to v1.0 (all edges with satisfied cooldowns are eligible).
- Edges whose triggers do not match any context key and are not parseable as comparison expressions are always eligible (unchanged from v1.0).
- An edge is only suppressed if it contains a comparison expression that explicitly evaluates to false.

#### Rationale

This strategy was chosen because:
1. **Backward compatible:** Without `--context`, behavior is identical to v1.0.
2. **Minimal trigger authoring burden:** Existing free-text triggers like `"noise_nearby"` continue to work.
3. **Useful expressiveness:** Designers can write `"hunger > 70"` in the trigger field and have it conditionally evaluated.
4. **Clear limitations:** We do NOT support boolean combinators (`AND`, `OR`), nested expressions, or string equality matching on context values. These are v3.0 candidates.

---

## 10. Backward Compatibility Design

### Preserved v1.0 Interfaces

| v1.0 Command | v2.0 Behavior | Compatible? |
|---|---|---|
| `init --name TEXT` | Behavior unchanged. New optional `--tags` flag added. | ✅ Fully compatible |
| `add-node --graph --id --type [--emotion] [--energy] [--desc] [--cues]` | Behavior unchanged | ✅ Fully compatible |
| `add-edge --graph --from --to --trigger [--weight] [--cooldown]` | Behavior unchanged | ✅ Fully compatible |
| `remove-node --graph --id` | Behavior unchanged | ✅ Fully compatible |
| `remove-edge --graph --from --to` | Behavior unchanged | ✅ Fully compatible |
| `edit-node --graph --id [--type] [--emotion] [--energy] [--desc] [--cues]` | Behavior unchanged | ✅ Fully compatible |
| `show --graph [--format]` | Conditionally adds `Tags:` line only when tags exist. Graphs without tags produce identical output to v1.0. | ✅ Fully compatible |
| `list` | Behavior unchanged when called without `--tag` | ✅ Fully compatible |
| `simulate --graph [--steps] [--seed]` | Behavior unchanged when called without `--context` | ✅ Fully compatible |
| `critique --graph` | Behavior unchanged | ✅ Fully compatible |
| `suggest --graph [--focus]` | Behavior unchanged | ✅ Fully compatible |

### Breaking Changes

None. All v1.0 JSON files are loadable by v2.0 without modification. The `metadata: {}` field gracefully handles the absence of `tags`. The `show --format text` output for graphs without tags is byte-for-byte identical to v1.0.

### Migration Strategy

No migration required. v1.0 graphs stored as JSON are fully compatible with v2.0. The `metadata.tags` field is read with a default of `[]` if absent.

---

## 11. Out of Scope for v2.0

The following features are intentionally excluded:

- **No compound trigger expressions with boolean combinators.** Trigger expressions support simple `key op value` comparisons but not `AND`/`OR` logic. A trigger DSL is a v3.0 candidate.
- **No string equality matching for context values.** Context comparisons only support numeric operators. String matching (e.g., `time_of_day == night`) is not supported. Substring key presence is used instead.
- **No `import` / `export` commands.** Still deferred to a future version.
- **No persistence backend beyond JSON.** SQLite remains a future option; `storage.py` isolation makes this a single-module change.
- **No graphical UI or TUI.** CLI-only.
- **No multi-graph simulation.** Single graph at a time.
- **No user-defined templates.** Only built-in templates are supported. A `template --save` command is a v3.0 candidate.

---

## 12. Design Decision Log

### v1.0 Decisions (Retained)

| Decision | Rationale | Forward-Looking Consideration |
|---|---|---|
| **11 commands** — core CRUD + show/list/simulate + edit-node + 2 AI | Full author→visualize→simulate→critique loop | v2.0 adds `template`, `edit-edge`, `edit-graph` as new commands |
| **`metadata` field (always `{}` in v1.0)** | Structured extension point | v2.0 stores `tags` here without schema migration |
| **Isolate data access in `storage.py`** | Single point of change for storage backend | Unchanged in v2.0; tags live in existing JSON structure |
| **Separate `renderer.py`** | Output formatting independent of business logic | v2.0 extends renderer for tags display and context header |
| **Individual JSON files per graph** | Simple, human-readable, git-friendly | No migration needed for v2.0 tag support |

### v2.0 New Decisions

| Decision | Rationale | Forward-Looking Consideration |
|---|---|---|
| **Tags in `metadata.tags`** rather than top-level field | Preserves v1.0 JSON schema. No migration needed. `metadata` was explicitly designed as an extension point. | v3.0 can add `author`, `version`, `species` to metadata the same way. |
| **`list --tag` uses AND semantics** | When filtering by multiple tags, AND is the more useful default (narrowing). OR would return too many results for project organization. | v3.0 could add `--tag-mode or` flag if needed. |
| **`--tags` replaces (not appends)** | Simpler mental model. Users provide the complete tag set. Matches `edit-node --cues` behavior (replace, not merge). | If append/remove is needed, v3.0 can add `--add-tag` / `--remove-tag`. |
| **`templates.py` as a separate module** | Template data is pure data; keeping it separate from command logic follows SRP. Easy to add templates later. | v3.0 can add template discovery from a `~/.straygraph/templates/` directory. |
| **Context matching uses substring + numeric comparison** | Strikes a balance between simplicity and usefulness. Substring match handles presence-based triggers; numeric comparison handles threshold-based triggers. | v3.0 can add a full expression parser or DSL without changing the `--context` CLI interface. |
| **Context does not suppress non-matching edges** | Avoids the "nothing fires" problem. Unmatched edges remain eligible, so the cat always has something to do. Only explicit false comparisons suppress. | Safer default; designers opt-in to suppression by writing comparison expressions. |
| **`edit-edge` identified by `(from, to)` pair** | Consistent with v1.0 uniqueness constraint. No new identifier system needed. | If v3.0 allows multiple edges between the same pair, an edge ID would be needed. |
| **`show` Tags line conditional** | Only displayed when tags exist. Graphs without tags produce byte-for-byte identical output to v1.0, ensuring perfect backward compatibility. | No further changes needed for tag display. |