# SDD v1.0 — Stray Graph

## 1. Project Overview

- **Program Name:** Stray Graph
- **Version:** v1.0
- **Elevator Pitch:** A node-based CLI tool for authoring, visualizing, and AI-critiquing animal NPC behavior graphs — where every node is a cat behavior and every edge is the world pushing back.
- **Target Users:** Game designers, narrative designers, and indie developers building animal-centric games (e.g., Stray-like first-person animal worlds) who need to design believable non-verbal NPC behavior without writing code.
- **Core Value:** Bridges the gap between behavior tree theory (finite-state machines, FDG/GDC research) and the creative, emotionally-driven process of designing animal characters that *feel* alive — by making behavior authoring visual, graph-based, and AI-assisted.

### Research Grounding

| Source | Concept Applied |
|---|---|
| Generative Agents (UIST '23, Stanford) | Observation → Planning → Reflection architecture for believable agent behavior |
| FDG 2025 — Conversational Interactions with Procedural Generators | LLM-assisted authoring of procedural game content |
| FDG 2025 — Emergent Narratives with Composable Story Sifting Patterns | Composable behavior patterns that produce emergent stories |
| CHI 2025 — Paratrouper / Character Design | 7-dimension character design framework (appearance, personality, abilities, etc.) |
| GDC 2025 — Inworld NPC Memory | Emotional persistence and memory in NPC interactions |

---

## 2. CLI Interface Specification

The program entry point is `v1/main.py`. All commands are invoked as:

```bash
uv run main.py <command> [options]
```

### Command Table

| Command | Arguments | Description | Example |
|---|---|---|---|
| `init` | `--name TEXT` (required) | Create a new empty behavior graph and persist it as JSON | `uv run main.py init --name "alley_cat"` |
| `add-node` | `--graph TEXT --id TEXT --type TYPE [--emotion EMOTION] [--energy ENERGY] [--desc TEXT] [--cues TEXT]` | Add a behavior node to an existing graph | `uv run main.py add-node --graph alley_cat --id sleep --type rest --emotion calm --energy low --desc "Curls up in a sunbeam" --cues "eyes_closed,tail_wrapped,slow_breathing"` |
| `add-edge` | `--graph TEXT --from TEXT --to TEXT --trigger TEXT [--weight FLOAT] [--cooldown INT]` | Add a trigger edge between two existing nodes | `uv run main.py add-edge --graph alley_cat --from sleep --to explore --trigger "noise_nearby" --weight 0.8` |
| `remove-node` | `--graph TEXT --id TEXT` | Remove a node and all edges connected to it | `uv run main.py remove-node --graph alley_cat --id sleep` |
| `remove-edge` | `--graph TEXT --from TEXT --to TEXT` | Remove a specific directed edge | `uv run main.py remove-edge --graph alley_cat --from sleep --to explore` |
| `edit-node` | `--graph TEXT --id TEXT [--type TYPE] [--emotion EMOTION] [--energy ENERGY] [--desc TEXT] [--cues TEXT]` | Update one or more fields on an existing node. Only provided fields are changed. | `uv run main.py edit-node --graph alley_cat --id sleep --cues "eyes_closed,purring"` |
| `show` | `--graph TEXT [--format {text,mermaid}]` | Display graph contents. Default format: `text` | `uv run main.py show --graph alley_cat --format mermaid` |
| `list` | (none) | List all saved behavior graphs | `uv run main.py list` |
| `simulate` | `--graph TEXT [--steps INT] [--seed INT]` | Run a weighted random-walk simulation. Default steps: `10` | `uv run main.py simulate --graph alley_cat --steps 20` |
| `critique` | `--graph TEXT` | AI-powered design analysis (requires `ANTHROPIC_API_KEY`) | `uv run main.py critique --graph alley_cat` |
| `suggest` | `--graph TEXT [--focus TEXT]` | AI-powered suggestions (requires `ANTHROPIC_API_KEY`) | `uv run main.py suggest --graph alley_cat --focus "fear_responses"` |

### Argument Constraints

The following arguments accept only values from fixed sets. Any value outside the set produces exit code 2 and a usage hint.

**`--type` (BehaviorNode type):**  `rest` | `explore` | `social` | `survival` | `play` | `idle`

**`--emotion` (optional):**  `calm` | `curious` | `fearful` | `playful` | `aggressive` | `content` | `focused`

**`--energy` (optional):**  `low` | `medium` | `high`

**`--format` for `show`:**  `text` | `mermaid`  (default: `text`)

**`--cues`:** Comma-separated string of visible cue identifiers (free text, no spaces around commas). Example: `"ears_flat,tail_low,hissing"`. Parsed into a `list[str]` by splitting on `,`.

**`--weight`:** Float in range `[0.0, 1.0]`. Values outside this range produce exit code 2 with: `Error: Weight must be between 0.0 and 1.0.`

**`--cooldown`:** Non-negative integer (≥ 0). Negative values produce exit code 2 with: `Error: Cooldown must be a non-negative integer.`

**`--steps`:** Positive integer (≥ 1). Zero or negative values produce exit code 2 with: `Error: Steps must be a positive integer.`

#### Identifier Constraints

The `--name` argument (on `init`) and `--id` argument (on `add-node`, `edit-node`, `remove-node`) must match the regex `^[a-z0-9_]+$` — lowercase ASCII letters, digits, and underscores only. If the value contains uppercase letters, spaces, hyphens, or any other characters, the program prints to stderr:

```
Error: '<value>' is not a valid identifier. Use only lowercase letters, digits, and underscores.
```

Exit code 2.

### Ordering Rules

Deterministic ordering is required for reproducible output:

- **`list` command:** Graphs are sorted by filename ascending (i.e., alphabetical by graph name).
- **`show` command:** Nodes are displayed in insertion order (the order they were added via `add-node`). Edges are displayed in insertion order.
- **`show --format mermaid`:** The initial transition `[*] -->` points to the first node in insertion order. Edges follow insertion order.
- **`simulate` command:** Step 1 starts at the first node in insertion order.

### Exact Output Formats

#### `init`

```
Created behavior graph: <name>
```

#### `add-node`

```
Added node [<id>] to graph '<graph>'
```

#### `add-edge`

```
Added edge: <from> --[<trigger>]--> <to>
```

#### `edit-node`

```
Updated node [<id>] in graph '<graph>'
```

#### `remove-node`

```
Removed node [<id>] and <N> connected edge(s) from graph '<graph>'
```

#### `remove-edge`

```
Removed edge: <from> --[<trigger>]--> <to>
```

#### `list`

One graph per line, sorted alphabetically by name. If no graphs exist, prints exactly `No graphs found.` and exits 0.

Format per line (fields separated by exactly four spaces):

```
<name>    <N> nodes, <M> edges    (updated: <YYYY-MM-DD HH:MM>)
```

Example:

```
alley_cat    3 nodes, 4 edges    (updated: 2026-03-18 12:30)
house_cat    6 nodes, 9 edges    (updated: 2026-03-18 14:00)
```

#### `show --format text`

```
Graph: <name>
Description: <description or "(none)">
Nodes: <count>    Edges: <count>

Nodes:
  [<id>] type=<type> emotion=<emotion or "-"> energy=<energy or "-">
         desc: <description or "(none)">
         cues: <comma-separated visible_cues or "(none)">

Edges:
  <from> --[<trigger>]--> <to>    weight=<weight> cooldown=<cooldown>
```

Full example with exact spacing:

```
Graph: alley_cat
Description: A cautious alley cat
Nodes: 2    Edges: 1

Nodes:
  [sleep] type=rest emotion=calm energy=low
          desc: Curls up in a sunbeam
          cues: eyes_closed, tail_wrapped
  [explore] type=explore emotion=curious energy=medium
            desc: Roaming the alley
            cues: ears_forward, tail_up

Edges:
  sleep --[noise_nearby]--> explore    weight=0.8 cooldown=0
```

#### `show --format mermaid`

```
stateDiagram-v2
    [*] --> <first_node_id>
    <from> --> <to> : <trigger>
    ...
```

#### `simulate`

```
Simulation of '<graph>' (<N> steps, seed=<seed or "random">):
  Step 1:  [<node_id>] <description or node_id>
  Step 2:  [<node_id>] <description or node_id>  <-- via "<trigger>"
  ...
  Step N:  [<node_id>] <description or node_id>  <-- via "<trigger>"
```

**Simulation rules:**

1. Step 1 always starts at the first node in the graph's node list (insertion order).
2. Each subsequent step is chosen by weighted random selection among **eligible** outgoing edges of the current node (using `random.choices` with edge weights). An edge is eligible if its cooldown counter has reached zero.
3. After an edge fires, its cooldown counter resets to the edge's `cooldown` value. All edge cooldown counters decrement by 1 at each step (minimum 0).
4. **No outgoing edges at all:** The simulation prints `  Step X:  [<node_id>] (stuck — no outgoing edges)` and terminates early.
5. **Outgoing edges exist but all are on cooldown:** The simulation prints `  Step X:  [<node_id>] (waiting — all edges on cooldown)` and the cat remains on the same node. The step still counts and cooldowns still decrement. Simulation continues to the next step.
6. **Early termination header:** The header always displays the *requested* step count (`<N>`), even if the simulation terminates early due to rule 4. For example, `simulate --steps 10` that gets stuck at step 3 still prints `Simulation of '<graph>' (10 steps, seed=<seed>):`.

#### `critique`

```
=== AI Critique for '<graph>' ===

<Claude API response text>
```

If `ANTHROPIC_API_KEY` is not set:

```
Error: ANTHROPIC_API_KEY not set. The 'critique' command requires an API key.
Set it with: export ANTHROPIC_API_KEY=sk-ant-...
All other commands work without an API key.
```

Exit code 1.

#### `suggest`

```
=== AI Suggestions for '<graph>' ===

<Claude API response text>
```

Same API key error behavior as `critique`.

---

## 3. Data Model

### BehaviorGraph

| Field | Type | Description | Required |
|---|---|---|---|
| name | str | Unique graph identifier. Must match `^[a-z0-9_]+$`. | Yes |
| description | str | Free-text description of the graph | No (default: empty string) |
| created_at | str | ISO 8601 creation timestamp (e.g., `2026-03-18T10:00:00`) | Yes |
| updated_at | str | ISO 8601 last-modification timestamp | Yes |
| nodes | list[BehaviorNode] | All behavior nodes. Order is stable (insertion order, preserved across save/load). | Yes |
| edges | list[BehaviorEdge] | All trigger edges. Order is stable (insertion order, preserved across save/load). | Yes |
| metadata | dict | Reserved for future extension (unused in v1.0, always `{}`) | No |

### BehaviorNode

| Field | Type | Description | Required |
|---|---|---|---|
| id | str | Unique node ID within the graph. Must match `^[a-z0-9_]+$`. | Yes |
| type | str | One of: `rest`, `explore`, `social`, `survival`, `play`, `idle` | Yes |
| emotion | str | One of: `calm`, `curious`, `fearful`, `playful`, `aggressive`, `content`, `focused` | No (default: empty string) |
| energy | str | One of: `low`, `medium`, `high` | No (default: empty string) |
| description | str | Natural-language description of the behavior | No (default: empty string) |
| visible_cues | list[str] | Observable body-language cues. Set via `--cues` on `add-node` or `edit-node`. | No (default: empty list) |

### BehaviorEdge

| Field | Type | Description | Required |
|---|---|---|---|
| from_node | str | Source node ID (must exist in graph) | Yes |
| to_node | str | Target node ID (must exist in graph) | Yes |
| trigger | str | Trigger condition string (free text, e.g., `noise_nearby`, `hunger > 70`) | Yes |
| weight | float | Transition probability weight, range `[0.0, 1.0]` | No (default: `1.0`) |
| cooldown | int | Minimum simulation steps before this edge can fire again, `>= 0` | No (default: `0`) |

### Uniqueness Constraints

- No two nodes in the same graph may share an `id`.
- No two edges in the same graph may share the same `(from_node, to_node)` pair.

### Storage Format

Each graph is persisted as a single JSON file at `~/.straygraph/graphs/<name>.json`. The JSON structure mirrors the data model exactly. Lists preserve insertion order.

```json
{
  "name": "alley_cat",
  "description": "A cautious alley cat that warms up to the player over time",
  "created_at": "2026-03-18T10:00:00",
  "updated_at": "2026-03-18T12:30:00",
  "metadata": {},
  "nodes": [
    {
      "id": "sleep",
      "type": "rest",
      "emotion": "calm",
      "energy": "low",
      "description": "Curls up in a sunbeam behind the dumpster",
      "visible_cues": ["eyes_closed", "tail_wrapped", "slow_breathing"]
    }
  ],
  "edges": [
    {
      "from_node": "sleep",
      "to_node": "alert",
      "trigger": "noise_nearby",
      "weight": 0.8,
      "cooldown": 0
    }
  ]
}
```

---

## 4. Module Design

```mermaid
graph TD
    A[main.py — CLI Entry Point] --> B[commands.py — Command Handlers]
    B --> C[graph_model.py — Data Classes & Validation]
    B --> D[storage.py — JSON Persistence]
    B --> E[simulator.py — Random Walk Engine]
    B --> F[ai_engine.py — Claude API Wrapper]
    B --> G[renderer.py — Output Formatting]
    D --> H[(~/.straygraph/graphs/*.json)]
    F --> I[Anthropic API]
```

### Module Responsibilities

| Module | Est. Lines | Responsibility |
|---|---|---|
| `main.py` | ~90 | CLI entry point using `click`. Defines all 11 commands with argument types, enum constraints via `click.Choice`, and default values. Routes to `commands.py`. |
| `commands.py` | ~130 | Business logic for each command. Orchestrates calls to `storage`, `graph_model`, `simulator`, `ai_engine`, and `renderer`. Handles API-key check for AI commands. |
| `graph_model.py` | ~70 | `BehaviorGraph`, `BehaviorNode`, `BehaviorEdge` as Python `dataclass` objects. Includes validation (identifier format, duplicate ID, edge reference, enum). Provides `to_dict()` / `from_dict()`. |
| `storage.py` | ~40 | `save_graph(graph)`, `load_graph(name)`, `list_graphs()`. All operate on `~/.straygraph/graphs/`. Creates directory on first use. `list_graphs()` returns graphs sorted alphabetically by name. |
| `simulator.py` | ~50 | `simulate(graph, steps, seed)` → `list[SimStep]`. Weighted random walk with cooldown tracking. Handles stuck and all-on-cooldown cases. |
| `ai_engine.py` | ~50 | `critique(graph_json)` and `suggest(graph_json, focus)`. Deferred `import anthropic`. Returns raw response text. Raises `RuntimeError` on API failure. |
| `renderer.py` | ~60 | `render_text(graph)`, `render_mermaid(graph)`, `render_simulation(steps)`, `render_list(graphs)`. Each returns a string matching the exact output format spec. |
| **Total** | **~490** | |

### Dependency Strategy

The project uses **`uv`** as its package manager. Dependencies are declared in `requirements.txt`.

Install `uv` if not already present:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Core dependencies** (required):

- `click` — CLI framework

**Optional dependencies** (required only for `critique` and `suggest`):

- `anthropic` — Claude API client

The `anthropic` package is declared in `pyproject.toml` so that `uv sync` installs everything into an isolated virtual environment. However, all commands **except `critique` and `suggest`** work without `anthropic` installed. If `anthropic` is not importable, those commands print:

```
Error: The 'anthropic' package is not installed. Install it with: uv pip install anthropic
All other commands work without it.
```

Exit code 1. The import is deferred (inside `ai_engine.py` function bodies, not at module top level).

---

## 5. Error Handling

| Scenario | Error Message (stderr) | Exit Code |
|---|---|---|
| `--name` or `--id` does not match `^[a-z0-9_]+$` | `Error: '<value>' is not a valid identifier. Use only lowercase letters, digits, and underscores.` | 2 |
| `--graph` refers to nonexistent graph | `Error: Graph '<name>' not found. Use 'uv run main.py list' to see available graphs.` | 1 |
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

---

## 6. Test Cases

All tests assume a clean state (no pre-existing graphs in `~/.straygraph/graphs/`). Tests are sequential — each builds on the state left by prior tests. All commands are run from the `v1/` directory.

**Validation philosophy:** Every test specifies an exact stdout or stderr string. For multi-line outputs (`list`, `show`, `simulate`), the exact expected output is provided in full so that pass/fail can be determined by byte-for-byte comparison. The `simulate` test uses `--seed 42` to make the random walk deterministic.

| # | Input Command | Exact Expected Output | Pass Condition |
|---|---|---|---|
| 1 | `uv run main.py init --name "test_cat"` | stdout: `Created behavior graph: test_cat` | Exact stdout match, exit code 0, `~/.straygraph/graphs/test_cat.json` exists |
| 2 | `uv run main.py add-node --graph test_cat --id sleep --type rest --emotion calm --energy low --desc "Napping in sunbeam" --cues "eyes_closed,tail_wrapped,slow_breathing"` | stdout: `Added node [sleep] to graph 'test_cat'` | Exact stdout match, exit code 0 |
| 3 | `uv run main.py add-node --graph test_cat --id explore --type explore --emotion curious --energy medium --desc "Roaming the alley" --cues "ears_forward,tail_up"` | stdout: `Added node [explore] to graph 'test_cat'` | Exact stdout match, exit code 0 |
| 4 | `uv run main.py add-node --graph test_cat --id alert --type survival --emotion fearful --energy high --desc "Ears up, scanning"` | stdout: `Added node [alert] to graph 'test_cat'` | Exact stdout match, exit code 0 |
| 5 | `uv run main.py add-edge --graph test_cat --from sleep --to explore --trigger "noise_nearby" --weight 0.8` | stdout: `Added edge: sleep --[noise_nearby]--> explore` | Exact stdout match, exit code 0 |
| 6 | `uv run main.py add-edge --graph test_cat --from explore --to alert --trigger "danger_detected" --weight 0.6` | stdout: `Added edge: explore --[danger_detected]--> alert` | Exact stdout match, exit code 0 |
| 7 | `uv run main.py list` | stdout: `test_cat    3 nodes, 2 edges    (updated: <YYYY-MM-DD HH:MM>)` | Exact match except `<YYYY-MM-DD HH:MM>` which is checked as a valid datetime pattern. Single line, exit code 0. |
| 8 | `uv run main.py show --graph test_cat` | stdout (exact): `Graph: test_cat\nDescription: (none)\nNodes: 3    Edges: 2\n\nNodes:\n  [sleep] type=rest emotion=calm energy=low\n          desc: Napping in sunbeam\n          cues: eyes_closed, tail_wrapped, slow_breathing\n  [explore] type=explore emotion=curious energy=medium\n            desc: Roaming the alley\n            cues: ears_forward, tail_up\n  [alert] type=survival emotion=fearful energy=high\n          desc: Ears up, scanning\n          cues: (none)\n\nEdges:\n  sleep --[noise_nearby]--> explore    weight=0.8 cooldown=0\n  explore --[danger_detected]--> alert    weight=0.6 cooldown=0` | Exact stdout match, exit code 0 |
| 9 | `uv run main.py show --graph test_cat --format mermaid` | stdout (exact): `stateDiagram-v2\n    [*] --> sleep\n    sleep --> explore : noise_nearby\n    explore --> alert : danger_detected` | Exact stdout match, exit code 0 |
| 10 | `uv run main.py simulate --graph test_cat --steps 3 --seed 42` | stdout: `Simulation of 'test_cat' (3 steps, seed=42):\n  Step 1:  [sleep] Napping in sunbeam\n  Step 2:  [explore] Roaming the alley  <-- via "noise_nearby"\n  Step 3:  [alert] Ears up, scanning  <-- via "danger_detected"` | Exact stdout match (deterministic under seed 42 with these weights), exit code 0 |
| 11 | `uv run main.py edit-node --graph test_cat --id sleep --cues "eyes_closed,purring"` | stdout: `Updated node [sleep] in graph 'test_cat'` | Exact stdout match, exit code 0 |
| 12 | `uv run main.py remove-node --graph test_cat --id alert` | stdout: `Removed node [alert] and 1 connected edge(s) from graph 'test_cat'` | Exact stdout match, exit code 0 |
| 13 | `uv run main.py add-node --graph test_cat --id sleep --type rest` | stderr: `Error: Node 'sleep' already exists in graph 'test_cat'.` | Exact stderr match, exit code 1 |
| 14 | `uv run main.py show --graph nonexistent` | stderr: `Error: Graph 'nonexistent' not found. Use 'uv run main.py list' to see available graphs.` | Exact stderr match, exit code 1 |
| 15 | `uv run main.py add-node --graph test_cat --id flee --type invalid_type` | stderr contains: `Invalid value for '--type'` | stderr contains `Invalid value`, exit code 2 (Click-generated, exact wording varies by Click version) |
| 16 | `uv run main.py init --name "Bad-Name!"` | stderr: `Error: 'Bad-Name!' is not a valid identifier. Use only lowercase letters, digits, and underscores.` | Exact stderr match, exit code 2 |

---

## 7. AI Feature Specification

### Dependency Isolation

The `critique` and `suggest` commands are the **only** commands that require network access and the `anthropic` Python package. They are fully optional enhancements. The program's core functionality (graph authoring, display, simulation) works completely offline with zero external dependencies beyond `click`.

The `anthropic` import is **deferred** — it happens inside `ai_engine.py` function bodies, not at module top level. This means:

- `uv run main.py --help` works without `anthropic` installed
- All 9 non-AI commands work without `anthropic` installed
- All 9 non-AI commands work without `ANTHROPIC_API_KEY` set

### `critique` — Behavior Graph Design Critique

**System Prompt:**

```
You are a game designer and animal behaviorist reviewing a cat NPC behavior graph.
Analyze the graph for:
1. DEAD ENDS — nodes with no outgoing edges (cat gets stuck)
2. UNREACHABLE NODES — nodes with no incoming edges (never triggered)
3. EMOTIONAL INCONSISTENCY — transitions that violate emotional logic
   (e.g., calm → aggressive with no fear/alert intermediate)
4. MISSING BEHAVIORS — common cat behaviors absent from the graph
5. PLAYER READABILITY — can a player distinguish this cat's states
   through visible cues alone (no UI overlay)?

Format your response as:
DEAD ENDS: ...
UNREACHABLE: ...
EMOTIONAL GAPS: ...
MISSING BEHAVIORS: ...
PLAYER READABILITY: ...
OVERALL SCORE: X/10
ONE THING TO FIX FIRST: ...
```

**User message:** The full graph JSON (output of `graph.to_dict()`).

**Model:** `claude-sonnet-4-6`, max_tokens: `500`.

### `suggest` — AI Suggestion Engine

**System Prompt:**

```
You are a game designer specializing in animal NPC behavior.
Given a cat behavior graph and an optional focus area,
suggest 3 specific additions (nodes or edges) that would make
the cat feel more alive and believable.

For each suggestion, provide:
- WHAT: the node or edge to add (with exact id, type, trigger values)
- WHY: the behavioral/emotional rationale
- VISIBLE CUE: what the player would see
- RESEARCH: which game design principle this serves

Be specific to cats — not generic NPCs.
```

**User message:** The full graph JSON, followed by `\n\nFocus area: <focus>` if `--focus` was provided.

**Model:** `claude-sonnet-4-6`, max_tokens: `500`.

---

## 8. Built-in Behavior: Initial Graph State

When `init --name <name>` is called, the graph is created **empty** — zero nodes and zero edges. The user builds the graph incrementally via `add-node` and `add-edge`.

### Reference Template: `stray_cat`

For reference only (not loaded by any v1.0 command), this is the recommended starter graph for a stray cat NPC. All emotion values below are valid members of the v1.0 `--emotion` enum.

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> sleep : energy_low
    idle --> explore : curiosity > 50
    idle --> hunt : hunger > 70
    sleep --> idle : rested
    sleep --> alert : loud_noise
    explore --> idle : tired
    explore --> alert : danger_detected
    explore --> play : found_object
    hunt --> eat : caught_prey
    hunt --> idle : failed_hunt
    eat --> idle : full
    alert --> flee : threat_confirmed
    alert --> idle : false_alarm
    alert --> investigate : curiosity > threat
    flee --> hide : reached_cover
    hide --> idle : safe_timeout
    investigate --> idle : nothing_found
    investigate --> social : friendly_entity
    play --> idle : bored
    social --> idle : interaction_complete
    social --> flee : entity_hostile
```

| ID | Type | Emotion | Energy | Description |
|---|---|---|---|---|
| idle | idle | content | medium | Relaxed state, looking around casually |
| sleep | rest | calm | low | Curled up resting, recovering energy |
| explore | explore | curious | medium | Roaming and sniffing the environment |
| hunt | survival | focused | high | Tracking and ambushing prey |
| eat | survival | content | medium | Eating |
| alert | survival | fearful | high | Ears up, body tense, scanning for threat |
| flee | survival | fearful | high | Sprinting away from confirmed danger |
| hide | rest | fearful | low | Hiding behind cover, waiting until safe |
| investigate | explore | curious | medium | Cautiously approaching an unknown stimulus |
| play | play | playful | high | Interacting with an object (batting, chasing) |
| social | social | curious | medium | Interacting with a friendly entity |

---

## 9. Out of Scope for v1.0

The following features are intentionally excluded from v1.0. They are not forgotten — they are deliberate scope boundaries that keep the frozen interface small and leave room for v2.0 to add them without breaking backward compatibility.

- **No `import` / `export` commands.** Graphs are stored as human-readable JSON; users can copy files manually. Formal import/export can be added as new commands in v2.0.
- **No `template` command.** The reference template is documented above but not programmatically loadable. A `template` command is a clean v2.0 addition.
- **No `edit-edge` command.** Users must `remove-edge` + `add-edge` to change an edge. `edit-edge` can follow the `edit-node` pattern in v2.0.
- **No compound trigger expressions.** Triggers are free-text strings, not parsed boolean expressions. A trigger DSL (e.g., `hunger > 70 AND noise_nearby`) is a v2.0 candidate.
- **No persistence backend beyond JSON.** SQLite, PostgreSQL, or other backends are v2.0 territory. `storage.py` is isolated to make this migration a single-module change.
- **No graphical UI or TUI.** All interaction is plain CLI. A `rich` or `textual` TUI is a natural v2.0 extension.
- **No multi-graph simulation.** Simulation runs on one graph at a time. Cross-graph interactions (e.g., two cats meeting) are v2.0 scope.

---

## 10. Design Decision Log

| Decision | Rationale | Forward-Looking Consideration |
|---|---|---|
| **11 commands** — core CRUD + show/list/simulate + edit-node + 2 AI commands | Covers the full author→visualize→simulate→critique loop. `edit-node` ensures every data model field is reachable from the CLI. AI commands are optional. | v2.0 can add `export`, `import`, `template`, `edit-edge` as new commands without conflicting with any frozen interface. |
| **`edit-node` as a dedicated command** | Without it, `visible_cues` would be in the data model but not authorable from the CLI. Also lets users fix typos without remove+re-add. | v2.0 can add `edit-edge` following the same pattern. |
| **`focused` in the emotion enum** | Required for the `hunt` node in the reference template. Omitting it would create an inconsistency. | Enum can only grow in v2.0 (additions allowed, removals forbidden). |
| **AI commands degrade gracefully** | `anthropic` imported lazily inside function bodies. Missing package or key → clear error. All 9 non-AI commands work fully offline. | v2.0 can swap AI providers by only changing `ai_engine.py`. |
| **`uv` as package manager, `pyproject.toml` for deps** | `uv sync` creates an isolated venv; `uv run` executes within it. `requirements.txt` kept for CI compatibility. | v2.0 can add dependency groups to `pyproject.toml`. |
| **`click` with `click.Choice(...)` for enums** | Locks enums at CLI layer. Prevents invalid data in JSON. | v2.0 can extend enum sets without breaking existing inputs. |
| **Separate `--steps` and `--cooldown` error messages** | `--steps` requires ≥ 1 (positive), `--cooldown` requires ≥ 0 (non-negative). Distinct messages prevent ambiguity. | Validation wording is part of the frozen interface. |
| **Isolate data access in `storage.py`** | Single point of change for storage backend. | v2.0 SQLite migration modifies only this module. |
| **`dataclass` models with `to_dict()` / `from_dict()`** | Clean structure, easy serialization, field validation. | v2.0 can add fields with defaults without breaking existing data. |
| **`metadata` field (always `{}` in v1.0)** | Structured extension point. | v2.0 stores version, author, tags here without schema migration. |
| **Separate `renderer.py`** | Output formatting independent of business logic. | v2.0 can add `dot`, `json`, `rich` TUI output by modifying only `renderer.py`. |
| **`weight` + `cooldown` on edges** | Simulation supports probabilistic behavior and temporal constraints. Cooldown-blocked behavior explicitly specified (cat waits). | v2.0 can extend to compound triggers or state-dependent weights. |
| **`visible_cues` authorable via `--cues`** | Cats are non-verbal; players read state through body language. Field ensures designers think about readability. AI critique checks it. | Aligns with CHI 2025 Paratrouper diegetic interaction research. |
| **Pinned output formats + exact test cases** | Every command's stdout specified character-by-character. Tests validate by exact match (not substring). Enables automated v2.0 compat checks. | v2.0 test suite can `diff` output against v1.0 expected strings. |
| **`list` sorted alphabetically; nodes/edges in insertion order** | Deterministic output for reproducible testing. Insertion order is natural for user mental model. | Ordering rules are part of the frozen interface. |
| **`init` creates empty graph** | Small surface area. Templates are additive v2.0 content. | v2.0 `template` command adds no conflict. |
| **Individual JSON files per graph** | Simple, human-readable, git-friendly. | v2.0 can migrate to SQLite while keeping JSON for import/export. |
