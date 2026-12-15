"""JSON persistence for behavior graphs."""

import json
from pathlib import Path
from typing import List, Optional

from graph_model import BehaviorGraph

GRAPH_DIR = Path.home() / ".straygraph" / "graphs"


def _ensure_dir() -> None:
    GRAPH_DIR.mkdir(parents=True, exist_ok=True)


def _graph_path(name: str) -> Path:
    return GRAPH_DIR / f"{name}.json"


def save_graph(graph: BehaviorGraph) -> None:
    """Persist a graph to its JSON file."""
    _ensure_dir()
    path = _graph_path(graph.name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(graph.to_dict(), f, indent=2, ensure_ascii=False)


def load_graph(name: str) -> Optional[BehaviorGraph]:
    """Load a graph by name. Returns None if not found."""
    path = _graph_path(name)
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return BehaviorGraph.from_dict(data)
    except (json.JSONDecodeError, KeyError):
        return None


def list_graphs() -> List[BehaviorGraph]:
    """Return all saved graphs, sorted alphabetically by name."""
    _ensure_dir()
    graphs = []
    for path in sorted(GRAPH_DIR.glob("*.json")):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            graphs.append(BehaviorGraph.from_dict(data))
        except (json.JSONDecodeError, KeyError):
            continue
    return graphs


def graph_exists(name: str) -> bool:
    return _graph_path(name).exists()
