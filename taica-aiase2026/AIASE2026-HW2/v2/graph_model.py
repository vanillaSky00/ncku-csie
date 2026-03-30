"""Data classes and validation for Stray Graph behavior graphs."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any, Optional

VALID_TYPES = ("rest", "explore", "social", "survival", "play", "idle")
VALID_EMOTIONS = ("calm", "curious", "fearful", "playful", "aggressive", "content", "focused")
VALID_ENERGIES = ("low", "medium", "high")
IDENTIFIER_RE = re.compile(r"^[a-z0-9_]+$")


def validate_identifier(value: str) -> None:
    """Raise ValueError if value is not a valid identifier."""
    if not IDENTIFIER_RE.match(value):
        raise ValueError(
            f"Error: '{value}' is not a valid identifier. "
            "Use only lowercase letters, digits, and underscores."
        )


@dataclass
class BehaviorNode:
    id: str
    type: str
    emotion: str = ""
    energy: str = ""
    description: str = ""
    visible_cues: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "emotion": self.emotion,
            "energy": self.energy,
            "description": self.description,
            "visible_cues": list(self.visible_cues),
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> BehaviorNode:
        return cls(
            id=d["id"],
            type=d["type"],
            emotion=d.get("emotion", ""),
            energy=d.get("energy", ""),
            description=d.get("description", ""),
            visible_cues=d.get("visible_cues", []),
        )


@dataclass
class BehaviorEdge:
    from_node: str
    to_node: str
    trigger: str
    weight: float = 1.0
    cooldown: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "from_node": self.from_node,
            "to_node": self.to_node,
            "trigger": self.trigger,
            "weight": self.weight,
            "cooldown": self.cooldown,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> BehaviorEdge:
        return cls(
            from_node=d["from_node"],
            to_node=d["to_node"],
            trigger=d["trigger"],
            weight=d.get("weight", 1.0),
            cooldown=d.get("cooldown", 0),
        )


@dataclass
class BehaviorGraph:
    name: str
    description: str = ""
    created_at: str = ""
    updated_at: str = ""
    nodes: List[BehaviorNode] = field(default_factory=list)
    edges: List[BehaviorEdge] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def touch(self) -> None:
        """Update the updated_at timestamp to now."""
        self.updated_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    def find_node(self, node_id: str) -> Optional[BehaviorNode]:
        for n in self.nodes:
            if n.id == node_id:
                return n
        return None

    def has_node(self, node_id: str) -> bool:
        return self.find_node(node_id) is not None

    def has_edge(self, from_node: str, to_node: str) -> bool:
        return any(e.from_node == from_node and e.to_node == to_node for e in self.edges)

    def get_tags(self) -> List[str]:
        """Return the graph's tags from metadata, defaulting to empty list."""
        return self.metadata.get("tags", [])

    def set_tags(self, tags: List[str]) -> None:
        """Replace the graph's tag list in metadata."""
        self.metadata["tags"] = tags

    def has_tag(self, tag: str) -> bool:
        """Check if the graph has a specific tag."""
        return tag in self.get_tags()

    def find_edge(self, from_node: str, to_node: str) -> Optional[BehaviorEdge]:
        for e in self.edges:
            if e.from_node == from_node and e.to_node == to_node:
                return e
        return None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "metadata": dict(self.metadata),
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> BehaviorGraph:
        return cls(
            name=d["name"],
            description=d.get("description", ""),
            created_at=d.get("created_at", ""),
            updated_at=d.get("updated_at", ""),
            metadata=d.get("metadata", {}),
            nodes=[BehaviorNode.from_dict(n) for n in d.get("nodes", [])],
            edges=[BehaviorEdge.from_dict(e) for e in d.get("edges", [])],
        )
