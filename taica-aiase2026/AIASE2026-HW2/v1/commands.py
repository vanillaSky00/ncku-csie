"""Business logic for each Stray Graph CLI command."""

from __future__ import annotations

import sys
from datetime import datetime

from graph_model import BehaviorGraph, BehaviorNode, BehaviorEdge, validate_identifier
import storage
import renderer
from simulator import simulate as run_simulation


def _error(msg: str, code: int = 1) -> None:
    """Print error to stderr and exit."""
    print(msg, file=sys.stderr)
    sys.exit(code)


def _load_or_die(graph_name: str) -> BehaviorGraph:
    """Load a graph or exit with error if not found or corrupted."""
    graph = storage.load_graph(graph_name)
    if graph is None:
        if storage.graph_exists(graph_name):
            _error(
                f"Error: Failed to parse graph file "
                f"'{storage._graph_path(graph_name)}'. File may be corrupted.",
                1,
            )
        else:
            _error(
                f"Error: Graph '{graph_name}' not found. "
                "Use 'uv run main.py list' to see available graphs.",
                1,
            )
    return graph


def _parse_cues(cues_str: str | None) -> list[str]:
    """Parse comma-separated cues string into a list."""
    if not cues_str:
        return []
    return [c.strip() for c in cues_str.split(",") if c.strip()]


def cmd_init(name: str) -> None:
    try:
        validate_identifier(name)
    except ValueError as e:
        _error(str(e), 2)

    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    graph = BehaviorGraph(
        name=name,
        created_at=now,
        updated_at=now,
    )
    storage.save_graph(graph)
    print(f"Created behavior graph: {name}")


def cmd_add_node(
    graph_name: str, node_id: str, node_type: str,
    emotion: str, energy: str, desc: str, cues: str | None,
) -> None:
    try:
        validate_identifier(node_id)
    except ValueError as e:
        _error(str(e), 2)

    graph = _load_or_die(graph_name)

    if graph.has_node(node_id):
        _error(f"Error: Node '{node_id}' already exists in graph '{graph_name}'.", 1)

    node = BehaviorNode(
        id=node_id,
        type=node_type,
        emotion=emotion or "",
        energy=energy or "",
        description=desc or "",
        visible_cues=_parse_cues(cues),
    )
    graph.nodes.append(node)
    graph.touch()
    storage.save_graph(graph)
    print(f"Added node [{node_id}] to graph '{graph_name}'")


def cmd_add_edge(
    graph_name: str, from_node: str, to_node: str,
    trigger: str, weight: float, cooldown: int,
) -> None:
    graph = _load_or_die(graph_name)

    if not graph.has_node(from_node):
        _error(
            f"Error: Node '{from_node}' not found in graph '{graph_name}'. "
            "Add it first with 'add-node'.",
            1,
        )
    if not graph.has_node(to_node):
        _error(
            f"Error: Node '{to_node}' not found in graph '{graph_name}'. "
            "Add it first with 'add-node'.",
            1,
        )
    if graph.has_edge(from_node, to_node):
        _error(
            f"Error: Edge from '{from_node}' to '{to_node}' "
            f"already exists in graph '{graph_name}'.",
            1,
        )

    edge = BehaviorEdge(
        from_node=from_node,
        to_node=to_node,
        trigger=trigger,
        weight=weight,
        cooldown=cooldown,
    )
    graph.edges.append(edge)
    graph.touch()
    storage.save_graph(graph)
    print(f"Added edge: {from_node} --[{trigger}]--> {to_node}")


def cmd_remove_node(graph_name: str, node_id: str) -> None:
    try:
        validate_identifier(node_id)
    except ValueError as e:
        _error(str(e), 2)

    graph = _load_or_die(graph_name)

    if not graph.has_node(node_id):
        _error(f"Error: Node '{node_id}' not found in graph '{graph_name}'.", 1)

    # Count and remove connected edges
    connected = [e for e in graph.edges if e.from_node == node_id or e.to_node == node_id]
    graph.edges = [e for e in graph.edges if e.from_node != node_id and e.to_node != node_id]
    graph.nodes = [n for n in graph.nodes if n.id != node_id]
    graph.touch()
    storage.save_graph(graph)
    print(f"Removed node [{node_id}] and {len(connected)} connected edge(s) from graph '{graph_name}'")


def cmd_remove_edge(graph_name: str, from_node: str, to_node: str) -> None:
    graph = _load_or_die(graph_name)

    edge = graph.find_edge(from_node, to_node)
    if edge is None:
        _error(
            f"Error: Edge from '{from_node}' to '{to_node}' "
            f"not found in graph '{graph_name}'.",
            1,
        )

    graph.edges = [e for e in graph.edges if not (e.from_node == from_node and e.to_node == to_node)]
    graph.touch()
    storage.save_graph(graph)
    print(f"Removed edge: {from_node} --[{edge.trigger}]--> {to_node}")


def cmd_edit_node(
    graph_name: str, node_id: str,
    node_type: str | None, emotion: str | None, energy: str | None,
    desc: str | None, cues: str | None,
) -> None:
    try:
        validate_identifier(node_id)
    except ValueError as e:
        _error(str(e), 2)

    graph = _load_or_die(graph_name)
    node = graph.find_node(node_id)

    if node is None:
        _error(f"Error: Node '{node_id}' not found in graph '{graph_name}'.", 1)

    if node_type is not None:
        node.type = node_type
    if emotion is not None:
        node.emotion = emotion
    if energy is not None:
        node.energy = energy
    if desc is not None:
        node.description = desc
    if cues is not None:
        node.visible_cues = _parse_cues(cues)

    graph.touch()
    storage.save_graph(graph)
    print(f"Updated node [{node_id}] in graph '{graph_name}'")


def cmd_show(graph_name: str, fmt: str) -> None:
    graph = _load_or_die(graph_name)

    if fmt == "mermaid":
        print(renderer.render_mermaid(graph))
    else:
        print(renderer.render_text(graph))


def cmd_list() -> None:
    graphs = storage.list_graphs()
    print(renderer.render_list(graphs))


def cmd_simulate(graph_name: str, steps: int, seed: int | None) -> None:
    graph = _load_or_die(graph_name)

    if not graph.nodes:
        _error(f"Error: Graph '{graph_name}' has no nodes. Add some first.", 1)

    sim_steps = run_simulation(graph, steps, seed)
    print(renderer.render_simulation(sim_steps, graph_name, steps, seed))


def cmd_critique(graph_name: str) -> None:
    graph = _load_or_die(graph_name)

    try:
        import ai_engine
        result = ai_engine.critique(graph.to_dict())
    except RuntimeError as e:
        _error(str(e), 1)

    print(f"=== AI Critique for '{graph_name}' ===")
    print()
    print(result)


def cmd_suggest(graph_name: str, focus: str | None) -> None:
    graph = _load_or_die(graph_name)

    try:
        import ai_engine
        result = ai_engine.suggest(graph.to_dict(), focus)
    except RuntimeError as e:
        _error(str(e), 1)

    print(f"=== AI Suggestions for '{graph_name}' ===")
    print()
    print(result)
