"""Claude API wrapper for critique and suggest commands.

The anthropic package is imported lazily inside function bodies so that
all other modules and commands work without it installed.
"""

from __future__ import annotations

import os
import json
from typing import Optional

CRITIQUE_SYSTEM = """You are a game designer and animal behaviorist reviewing a cat NPC behavior graph.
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
ONE THING TO FIX FIRST: ..."""

SUGGEST_SYSTEM = """You are a game designer specializing in animal NPC behavior.
Given a cat behavior graph and an optional focus area,
suggest 3 specific additions (nodes or edges) that would make
the cat feel more alive and believable.

For each suggestion, provide:
- WHAT: the node or edge to add (with exact id, type, trigger values)
- WHY: the behavioral/emotional rationale
- VISIBLE CUE: what the player would see
- RESEARCH: which game design principle this serves

Be specific to cats — not generic NPCs."""


def _check_deps(command_name: str) -> None:
    """Check that anthropic is installed and API key is set."""
    try:
        import anthropic  # noqa: F401
    except ImportError:
        raise RuntimeError(
            "Error: The 'anthropic' package is not installed. "
            "Install it with: uv add anthropic\n"
            "All other commands work without it."
        )
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError(
            f"Error: ANTHROPIC_API_KEY not set. The '{command_name}' command requires an API key.\n"
            "Set it with: export ANTHROPIC_API_KEY=sk-ant-...\n"
            "All other commands work without an API key."
        )


def _call_claude(system: str, user_message: str) -> str:
    """Make a Claude API call and return the response text."""
    import anthropic

    client = anthropic.Anthropic()
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        system=system,
        messages=[{"role": "user", "content": user_message}],
    )
    return response.content[0].text.strip()


def critique(graph_dict: dict) -> str:
    """Run AI critique on a behavior graph. Returns response text."""
    _check_deps("critique")
    try:
        return _call_claude(CRITIQUE_SYSTEM, json.dumps(graph_dict, indent=2))
    except Exception as e:
        if "RuntimeError" in type(e).__name__:
            raise
        raise RuntimeError("Error: AI service unavailable. Try again later.")


def suggest(graph_dict: dict, focus: Optional[str] = None) -> str:
    """Run AI suggestion on a behavior graph. Returns response text."""
    _check_deps("suggest")
    user_msg = json.dumps(graph_dict, indent=2)
    if focus:
        user_msg += f"\n\nFocus area: {focus}"
    try:
        return _call_claude(SUGGEST_SYSTEM, user_msg)
    except Exception as e:
        if "RuntimeError" in type(e).__name__:
            raise
        raise RuntimeError("Error: AI service unavailable. Try again later.")
