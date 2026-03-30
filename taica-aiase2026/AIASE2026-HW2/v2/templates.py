"""Built-in behavior graph templates for Stray Graph.

Each template is defined as a function returning a BehaviorGraph with
pre-populated nodes and edges. Template metadata (name, description,
node/edge counts) is registered in TEMPLATE_REGISTRY for listing.
"""

from __future__ import annotations

from datetime import datetime
from typing import Dict, Optional

from graph_model import BehaviorGraph, BehaviorNode, BehaviorEdge


# Registry: template_name -> (description, node_count, edge_count, factory_fn)
TEMPLATE_REGISTRY: Dict[str, tuple] = {}


def _register(name: str, description: str, node_count: int, edge_count: int):
    """Decorator to register a template factory function."""
    def decorator(fn):
        TEMPLATE_REGISTRY[name] = (description, node_count, edge_count, fn)
        return fn
    return decorator


def list_templates() -> list[tuple[str, str, int, int]]:
    """Return list of (name, description, node_count, edge_count) for all templates."""
    return [
        (name, desc, nc, ec)
        for name, (desc, nc, ec, _fn) in sorted(TEMPLATE_REGISTRY.items())
    ]


def get_template(name: str, as_name: str) -> Optional[BehaviorGraph]:
    """Create a new BehaviorGraph from a named template. Returns None if not found."""
    entry = TEMPLATE_REGISTRY.get(name)
    if entry is None:
        return None
    _desc, _nc, _ec, factory_fn = entry
    return factory_fn(as_name)


@_register("stray_cat", "A standard stray cat behavior graph", 11, 21)
def _stray_cat_template(graph_name: str) -> BehaviorGraph:
    """Build the stray_cat reference template from SDD v1.0 Section 8."""
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    nodes = [
        BehaviorNode(id="idle", type="idle", emotion="content", energy="medium",
                     description="Relaxed state, looking around casually"),
        BehaviorNode(id="sleep", type="rest", emotion="calm", energy="low",
                     description="Curled up resting, recovering energy"),
        BehaviorNode(id="explore", type="explore", emotion="curious", energy="medium",
                     description="Roaming and sniffing the environment"),
        BehaviorNode(id="hunt", type="survival", emotion="focused", energy="high",
                     description="Tracking and ambushing prey"),
        BehaviorNode(id="eat", type="survival", emotion="content", energy="medium",
                     description="Eating"),
        BehaviorNode(id="alert", type="survival", emotion="fearful", energy="high",
                     description="Ears up, body tense, scanning for threat"),
        BehaviorNode(id="flee", type="survival", emotion="fearful", energy="high",
                     description="Sprinting away from confirmed danger"),
        BehaviorNode(id="hide", type="rest", emotion="fearful", energy="low",
                     description="Hiding behind cover, waiting until safe"),
        BehaviorNode(id="investigate", type="explore", emotion="curious", energy="medium",
                     description="Cautiously approaching an unknown stimulus"),
        BehaviorNode(id="play", type="play", emotion="playful", energy="high",
                     description="Interacting with an object (batting, chasing)"),
        BehaviorNode(id="social", type="social", emotion="curious", energy="medium",
                     description="Interacting with a friendly entity"),
    ]

    edges = [
        BehaviorEdge(from_node="idle", to_node="sleep", trigger="energy_low"),
        BehaviorEdge(from_node="idle", to_node="explore", trigger="curiosity > 50"),
        BehaviorEdge(from_node="idle", to_node="hunt", trigger="hunger > 70"),
        BehaviorEdge(from_node="sleep", to_node="idle", trigger="rested"),
        BehaviorEdge(from_node="sleep", to_node="alert", trigger="loud_noise"),
        BehaviorEdge(from_node="explore", to_node="idle", trigger="tired"),
        BehaviorEdge(from_node="explore", to_node="alert", trigger="danger_detected"),
        BehaviorEdge(from_node="explore", to_node="play", trigger="found_object"),
        BehaviorEdge(from_node="hunt", to_node="eat", trigger="caught_prey"),
        BehaviorEdge(from_node="hunt", to_node="idle", trigger="failed_hunt"),
        BehaviorEdge(from_node="eat", to_node="idle", trigger="full"),
        BehaviorEdge(from_node="alert", to_node="flee", trigger="threat_confirmed"),
        BehaviorEdge(from_node="alert", to_node="idle", trigger="false_alarm"),
        BehaviorEdge(from_node="alert", to_node="investigate", trigger="curiosity > threat"),
        BehaviorEdge(from_node="flee", to_node="hide", trigger="reached_cover"),
        BehaviorEdge(from_node="hide", to_node="idle", trigger="safe_timeout"),
        BehaviorEdge(from_node="investigate", to_node="idle", trigger="nothing_found"),
        BehaviorEdge(from_node="investigate", to_node="social", trigger="friendly_entity"),
        BehaviorEdge(from_node="play", to_node="idle", trigger="bored"),
        BehaviorEdge(from_node="social", to_node="idle", trigger="interaction_complete"),
        BehaviorEdge(from_node="social", to_node="flee", trigger="entity_hostile"),
    ]

    return BehaviorGraph(
        name=graph_name,
        description="A standard stray cat behavior graph",
        created_at=now,
        updated_at=now,
        nodes=nodes,
        edges=edges,
    )
