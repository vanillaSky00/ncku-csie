"""Weighted random-walk simulation engine for behavior graphs."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Optional

from graph_model import BehaviorGraph


@dataclass
class SimStep:
    step_number: int
    node_id: str
    description: str
    trigger_used: Optional[str] = None
    status: str = ""  # "", "stuck", "waiting"


def simulate(graph: BehaviorGraph, steps: int, seed: Optional[int] = None) -> List[SimStep]:
    """Run a weighted random-walk simulation on the graph.

    Returns a list of SimStep objects representing each step.
    """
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
