"""Output formatting for Stray Graph CLI.

Each function returns a string matching the exact output format
specified in the SDD v1.0 / v2.0.
"""

from __future__ import annotations

from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from graph_model import BehaviorGraph
    from simulator import SimStep


def render_text(graph: BehaviorGraph) -> str:
    """Render graph as text format matching SDD show --format text spec."""
    lines = []
    desc = graph.description if graph.description else "(none)"
    lines.append(f"Graph: {graph.name}")
    lines.append(f"Description: {desc}")
    tags = graph.get_tags()
    if tags:
        lines.append(f"Tags: {', '.join(tags)}")
    lines.append(f"Nodes: {len(graph.nodes)}    Edges: {len(graph.edges)}")
    lines.append("")
    lines.append("Nodes:")

    for node in graph.nodes:
        emotion = node.emotion if node.emotion else "-"
        energy = node.energy if node.energy else "-"
        node_desc = node.description if node.description else "(none)"
        cues = ", ".join(node.visible_cues) if node.visible_cues else "(none)"

        # Indent desc/cues to align after "[<id>] "
        pad = " " * (2 + len(node.id) + 3)  # "  [" + id + "] "
        lines.append(f"  [{node.id}] type={node.type} emotion={emotion} energy={energy}")
        lines.append(f"{pad}desc: {node_desc}")
        lines.append(f"{pad}cues: {cues}")

    lines.append("")
    lines.append("Edges:")

    for edge in graph.edges:
        lines.append(
            f"  {edge.from_node} --[{edge.trigger}]--> {edge.to_node}"
            f"    weight={edge.weight} cooldown={edge.cooldown}"
        )

    return "\n".join(lines)


def render_mermaid(graph: BehaviorGraph) -> str:
    """Render graph as Mermaid stateDiagram-v2 format."""
    lines = ["stateDiagram-v2"]

    if graph.nodes:
        lines.append(f"    [*] --> {graph.nodes[0].id}")

    for edge in graph.edges:
        lines.append(f"    {edge.from_node} --> {edge.to_node} : {edge.trigger}")

    return "\n".join(lines)


def render_list(graphs: list) -> str:
    """Render the list of graphs matching SDD list output spec."""
    if not graphs:
        return "No graphs found."

    lines = []
    for g in graphs:
        # Parse updated_at to display format
        ts = g.updated_at
        try:
            display_ts = ts[:16].replace("T", " ")
        except (IndexError, TypeError):
            display_ts = "unknown"

        lines.append(
            f"{g.name}    {len(g.nodes)} nodes, {len(g.edges)} edges"
            f"    (updated: {display_ts})"
        )

    return "\n".join(lines)


def render_simulation(steps: List[SimStep], graph_name: str, num_steps: int, seed,
                      context: dict | None = None) -> str:
    """Render simulation output matching SDD simulate spec."""
    seed_str = str(seed) if seed is not None else "random"
    lines = [f"Simulation of '{graph_name}' ({num_steps} steps, seed={seed_str}):"]

    if context:
        ctx_str = ", ".join(f"{k}={v}" for k, v in context.items())
        lines.append(f"Context: {ctx_str}")

    for s in steps:
        if s.status == "stuck":
            lines.append(
                f"  Step {s.step_number}:  [{s.node_id}] (stuck — no outgoing edges)"
            )
        elif s.status == "waiting":
            lines.append(
                f"  Step {s.step_number}:  [{s.node_id}] (waiting — all edges on cooldown)"
            )
        elif s.trigger_used:
            lines.append(
                f"  Step {s.step_number}:  [{s.node_id}] {s.description}"
                f'  <-- via "{s.trigger_used}"'
            )
        else:
            # Step 1 — no trigger
            lines.append(f"  Step {s.step_number}:  [{s.node_id}] {s.description}")

    return "\n".join(lines)


def render_template_list(templates: list[tuple[str, str, int, int]]) -> str:
    """Render the list of available templates matching SDD template --list spec."""
    lines = ["Available templates:"]
    for name, desc, node_count, edge_count in templates:
        lines.append(f"  {name}    {node_count} nodes, {edge_count} edges    {desc}")
    return "\n".join(lines)
