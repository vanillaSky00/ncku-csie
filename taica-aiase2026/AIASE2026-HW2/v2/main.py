#!/usr/bin/env python3
"""Stray Graph — A node-based CLI tool for authoring animal NPC behavior graphs.

Entry point: uv run main.py <command> [options]
"""

import sys
import click

import commands

VALID_TYPES = ["rest", "explore", "social", "survival", "play", "idle"]
VALID_EMOTIONS = ["calm", "curious", "fearful", "playful", "aggressive", "content", "focused"]
VALID_ENERGIES = ["low", "medium", "high"]
VALID_FORMATS = ["text", "mermaid"]


class WeightParamType(click.ParamType):
    """Custom param type for weight validation: float in [0.0, 1.0]."""
    name = "float"

    def convert(self, value, param, ctx):
        try:
            fval = float(value)
        except (ValueError, TypeError):
            self.fail(f"'{value}' is not a valid float.", param, ctx)
        if fval < 0.0 or fval > 1.0:
            click.echo("Error: Weight must be between 0.0 and 1.0.", err=True)
            ctx.exit(2)
        return fval


class CooldownParamType(click.ParamType):
    """Custom param type for cooldown: non-negative integer."""
    name = "integer"

    def convert(self, value, param, ctx):
        try:
            ival = int(value)
        except (ValueError, TypeError):
            self.fail(f"'{value}' is not a valid integer.", param, ctx)
        if ival < 0:
            click.echo("Error: Cooldown must be a non-negative integer.", err=True)
            ctx.exit(2)
        return ival


class StepsParamType(click.ParamType):
    """Custom param type for steps: positive integer >= 1."""
    name = "integer"

    def convert(self, value, param, ctx):
        try:
            ival = int(value)
        except (ValueError, TypeError):
            self.fail(f"'{value}' is not a valid integer.", param, ctx)
        if ival < 1:
            click.echo("Error: Steps must be a positive integer.", err=True)
            ctx.exit(2)
        return ival


@click.group()
def cli():
    """Stray Graph — node-based cat NPC behavior graph designer."""
    pass


@cli.command()
@click.option("--name", required=True, help="Graph name (lowercase, digits, underscores)")
@click.option("--tags", default=None, help="Comma-separated tags")
def init(name, tags):
    """Create a new empty behavior graph."""
    commands.cmd_init(name, tags)


@cli.command("add-node")
@click.option("--graph", required=True, help="Target graph name")
@click.option("--id", "node_id", required=True, help="Unique node ID")
@click.option("--type", "node_type", required=True, type=click.Choice(VALID_TYPES, case_sensitive=True), help="Behavior type")
@click.option("--emotion", default=None, type=click.Choice(VALID_EMOTIONS, case_sensitive=True), help="Emotional tag")
@click.option("--energy", default=None, type=click.Choice(VALID_ENERGIES, case_sensitive=True), help="Energy level")
@click.option("--desc", default=None, help="Description")
@click.option("--cues", default=None, help="Comma-separated visible cues")
def add_node(graph, node_id, node_type, emotion, energy, desc, cues):
    """Add a behavior node to an existing graph."""
    commands.cmd_add_node(graph, node_id, node_type, emotion, energy, desc, cues)


@cli.command("add-edge")
@click.option("--graph", required=True, help="Target graph name")
@click.option("--from", "from_node", required=True, help="Source node ID")
@click.option("--to", "to_node", required=True, help="Target node ID")
@click.option("--trigger", required=True, help="Trigger condition")
@click.option("--weight", default=1.0, type=WeightParamType(), help="Transition weight [0.0-1.0]")
@click.option("--cooldown", default=0, type=CooldownParamType(), help="Cooldown steps (>= 0)")
def add_edge(graph, from_node, to_node, trigger, weight, cooldown):
    """Add a trigger edge between two existing nodes."""
    commands.cmd_add_edge(graph, from_node, to_node, trigger, weight, cooldown)


@cli.command("remove-node")
@click.option("--graph", required=True, help="Target graph name")
@click.option("--id", "node_id", required=True, help="Node ID to remove")
def remove_node(graph, node_id):
    """Remove a node and all its connected edges."""
    commands.cmd_remove_node(graph, node_id)


@cli.command("remove-edge")
@click.option("--graph", required=True, help="Target graph name")
@click.option("--from", "from_node", required=True, help="Source node ID")
@click.option("--to", "to_node", required=True, help="Target node ID")
def remove_edge(graph, from_node, to_node):
    """Remove a specific directed edge."""
    commands.cmd_remove_edge(graph, from_node, to_node)


@cli.command("edit-node")
@click.option("--graph", required=True, help="Target graph name")
@click.option("--id", "node_id", required=True, help="Node ID to edit")
@click.option("--type", "node_type", default=None, type=click.Choice(VALID_TYPES, case_sensitive=True), help="New behavior type")
@click.option("--emotion", default=None, type=click.Choice(VALID_EMOTIONS, case_sensitive=True), help="New emotional tag")
@click.option("--energy", default=None, type=click.Choice(VALID_ENERGIES, case_sensitive=True), help="New energy level")
@click.option("--desc", default=None, help="New description")
@click.option("--cues", default=None, help="New comma-separated visible cues")
def edit_node(graph, node_id, node_type, emotion, energy, desc, cues):
    """Update one or more fields on an existing node."""
    commands.cmd_edit_node(graph, node_id, node_type, emotion, energy, desc, cues)


@cli.command()
@click.option("--graph", required=True, help="Target graph name")
@click.option("--format", "fmt", default="text", type=click.Choice(VALID_FORMATS, case_sensitive=True), help="Output format")
def show(graph, fmt):
    """Display graph contents."""
    commands.cmd_show(graph, fmt)


@cli.command("list")
@click.option("--tag", multiple=True, help="Filter by tag (AND semantics, repeatable)")
def list_cmd(tag):
    """List all saved behavior graphs."""
    commands.cmd_list(tag)


@cli.command()
@click.option("--graph", required=True, help="Target graph name")
@click.option("--steps", default=10, type=StepsParamType(), help="Number of simulation steps")
@click.option("--seed", default=None, type=int, help="Random seed for reproducibility")
@click.option("--context", multiple=True, help="Environment context as key=value (repeatable)")
def simulate(graph, steps, seed, context):
    """Run a weighted random-walk simulation."""
    ctx = None
    if context:
        ctx = {}
        for entry in context:
            if "=" not in entry:
                click.echo(
                    f"Error: Invalid context format '{entry}'. Use key=value format.",
                    err=True,
                )
                raise SystemExit(2)
            key, value = entry.split("=", 1)
            ctx[key] = value
    commands.cmd_simulate(graph, steps, seed, ctx)


@cli.command()
@click.option("--graph", required=True, help="Target graph name")
def critique(graph):
    """AI-powered design analysis (requires ANTHROPIC_API_KEY)."""
    commands.cmd_critique(graph)


@cli.command()
@click.option("--graph", required=True, help="Target graph name")
@click.option("--focus", default=None, help="Focus area for suggestions")
def suggest(graph, focus):
    """AI-powered suggestions (requires ANTHROPIC_API_KEY)."""
    commands.cmd_suggest(graph, focus)


# --- v2.0 New Commands ---


@cli.command()
@click.option("--name", default=None, help="Template name to use")
@click.option("--as", "as_name", default=None, help="Name for the new graph")
@click.option("--list", "list_templates", is_flag=True, default=False, help="List available templates")
def template(name, as_name, list_templates):
    """Create a graph from a built-in template, or list available templates."""
    if list_templates:
        commands.cmd_template_list()
    elif name and as_name:
        commands.cmd_template_create(name, as_name)
    else:
        click.echo("Error: Provide --list, or both --name and --as.", err=True)
        raise SystemExit(2)


@cli.command("edit-edge")
@click.option("--graph", required=True, help="Target graph name")
@click.option("--from", "from_node", required=True, help="Source node ID")
@click.option("--to", "to_node", required=True, help="Target node ID")
@click.option("--trigger", default=None, help="New trigger condition")
@click.option("--weight", default=None, type=WeightParamType(), help="New weight [0.0-1.0]")
@click.option("--cooldown", default=None, type=CooldownParamType(), help="New cooldown (>= 0)")
def edit_edge(graph, from_node, to_node, trigger, weight, cooldown):
    """Update one or more fields on an existing edge."""
    if trigger is None and weight is None and cooldown is None:
        click.echo(
            "Error: No fields to update. Provide at least one of --trigger, --weight, or --cooldown.",
            err=True,
        )
        raise SystemExit(2)
    commands.cmd_edit_edge(graph, from_node, to_node, trigger, weight, cooldown)


@cli.command("edit-graph")
@click.option("--graph", required=True, help="Target graph name")
@click.option("--desc", default=None, help="New description")
@click.option("--tags", default=None, help="New comma-separated tags (replaces existing)")
def edit_graph(graph, desc, tags):
    """Update graph-level description and/or tags."""
    if desc is None and tags is None:
        click.echo(
            "Error: No fields to update. Provide at least one of --desc or --tags.",
            err=True,
        )
        raise SystemExit(2)
    commands.cmd_edit_graph(graph, desc, tags)


if __name__ == "__main__":
    cli()
