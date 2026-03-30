"""Weighted random-walk simulation engine for behavior graphs."""

from __future__ import annotations

import random
from dataclasses import dataclass
import re
from typing import Dict, List, Optional

from graph_model import BehaviorGraph, BehaviorEdge

# Pattern for numeric comparison expressions in triggers: "key op number"
_COMPARISON_RE = re.compile(
    r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*(>=|<=|!=|==|>|<)\s*(-?[0-9]+(?:\.[0-9]+)?)\s*$"
)


@dataclass
class SimStep:
    step_number: int
    node_id: str
    description: str
    trigger_used: Optional[str] = None
    status: str = ""  # "", "stuck", "waiting"


def _is_edge_eligible_by_context(edge: BehaviorEdge, context: Dict[str, str]) -> bool:
    """Determine if an edge is eligible given the current environment context.

    Returns True if the edge should remain eligible, False if it should be suppressed.
    Without context, all edges are eligible (v1.0 behavior).

    Strategy (from SDD v2.0 Section 9):
    - Tier 2: If trigger matches "key op number" and context has that key with a
      numeric value, evaluate the comparison. False => suppressed.
    - Tier 1 / Fallback: All other edges remain eligible.
    """
    if not context:
        return True

    m = _COMPARISON_RE.match(edge.trigger)
    if m:
        key, op, threshold_str = m.group(1), m.group(2), m.group(3)
        if key in context:
            try:
                ctx_val = float(context[key])
                threshold = float(threshold_str)
                ops = {
                    ">": ctx_val > threshold,
                    "<": ctx_val < threshold,
                    ">=": ctx_val >= threshold,
                    "<=": ctx_val <= threshold,
                    "==": ctx_val == threshold,
                    "!=": ctx_val != threshold,
                }
                return ops[op]
            except (ValueError, KeyError):
                pass  # Non-numeric context value; fall through to eligible

    # Tier 1 / Fallback: edge remains eligible
    return True


def simulate(
    graph: BehaviorGraph,
    steps: int,
    seed: Optional[int] = None,
    context: Optional[Dict[str, str]] = None,
) -> List[SimStep]:
    """Run a weighted random-walk simulation on the graph.

    Args:
        graph: The behavior graph to simulate.
        steps: Number of simulation steps.
        seed: Optional random seed for reproducibility.
        context: Optional environment context dict (key=value pairs) for
                 context-aware edge filtering (v2.0).

    Returns a list of SimStep objects representing each step.
    """
    ctx = context or {}
    if seed is not None:
        random.seed(seed)

    results: List[SimStep] = []
    if not graph.nodes:
        return results

    current_node = graph.nodes[0]

    # Track cooldown counters per edge (keyed by (from, to))
    cooldowns: dict[tuple[str, str], int] = {}
    for edge in graph.edges:
        cooldowns[(edge.from_node, edge.to_node)] = 0

    for step_num in range(1, steps + 1):
        desc = current_node.description if current_node.description else current_node.id

        if step_num == 1:
            results.append(SimStep(
                step_number=1,
                node_id=current_node.id,
                description=desc,
            ))
        else:
            # Find outgoing edges from current node
            outgoing = [e for e in graph.edges if e.from_node == current_node.id]

            if not outgoing:
                results.append(SimStep(
                    step_number=step_num,
                    node_id=current_node.id,
                    description=desc,
                    status="stuck",
                ))
                break

            # Filter eligible edges (cooldown reached zero)
            eligible = [e for e in outgoing if cooldowns.get((e.from_node, e.to_node), 0) <= 0]

            # Filter by environment context (v2.0)
            if ctx:
                eligible = [e for e in eligible if _is_edge_eligible_by_context(e, ctx)]

            if not eligible:
                results.append(SimStep(
                    step_number=step_num,
                    node_id=current_node.id,
                    description=desc,
                    status="waiting",
                ))
            else:
                weights = [e.weight for e in eligible]
                chosen_edge = random.choices(eligible, weights=weights, k=1)[0]

                # Reset cooldown for the fired edge
                cooldowns[(chosen_edge.from_node, chosen_edge.to_node)] = chosen_edge.cooldown

                # Move to the target node
                target = graph.find_node(chosen_edge.to_node)
                if target:
                    current_node = target
                desc = current_node.description if current_node.description else current_node.id

                results.append(SimStep(
                    step_number=step_num,
                    node_id=current_node.id,
                    description=desc,
                    trigger_used=chosen_edge.trigger,
                ))

        # Decrement all cooldowns by 1 (minimum 0)
        for key in cooldowns:
            if cooldowns[key] > 0:
                cooldowns[key] -= 1

    return results
