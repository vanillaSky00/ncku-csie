#!/usr/bin/env bash
# Stray Graph v2.0 — Full test suite (TC1–TC28)
# TC1–TC16: v1.0 backward compatibility (identical to v1 test suite)
# TC17–TC28: v2.0 new features
# Usage: bash test.sh
# Requires: uv environment set up in v2/

set -euo pipefail

PASS=0
FAIL=0

pass() { echo "  PASS TC$1"; PASS=$((PASS+1)); }
fail() { echo "  FAIL TC$1: $2"; FAIL=$((FAIL+1)); }

# Clean state
rm -f ~/.straygraph/graphs/test_cat.json
rm -f ~/.straygraph/graphs/my_stray.json

echo "=== Stray Graph v2.0 Test Suite ==="
echo "--- v1.0 Backward Compatibility (TC1–TC16) ---"

# TC1 — init
out=$(uv run main.py init --name "test_cat")
[ "$out" = "Created behavior graph: test_cat" ] \
  && [ -f ~/.straygraph/graphs/test_cat.json ] \
  && pass 1 || fail 1 "init output or file missing"

# TC2 — add-node sleep
out=$(uv run main.py add-node --graph test_cat --id sleep --type rest --emotion calm --energy low --desc "Napping in sunbeam" --cues "eyes_closed,tail_wrapped,slow_breathing")
[ "$out" = "Added node [sleep] to graph 'test_cat'" ] && pass 2 || fail 2 "got: $out"

# TC3 — add-node explore
out=$(uv run main.py add-node --graph test_cat --id explore --type explore --emotion curious --energy medium --desc "Roaming the alley" --cues "ears_forward,tail_up")
[ "$out" = "Added node [explore] to graph 'test_cat'" ] && pass 3 || fail 3 "got: $out"

# TC4 — add-node alert (no cues)
out=$(uv run main.py add-node --graph test_cat --id alert --type survival --emotion fearful --energy high --desc "Ears up, scanning")
[ "$out" = "Added node [alert] to graph 'test_cat'" ] && pass 4 || fail 4 "got: $out"

# TC5 — add-edge sleep->explore
out=$(uv run main.py add-edge --graph test_cat --from sleep --to explore --trigger "noise_nearby" --weight 0.8)
[ "$out" = "Added edge: sleep --[noise_nearby]--> explore" ] && pass 5 || fail 5 "got: $out"

# TC6 — add-edge explore->alert
out=$(uv run main.py add-edge --graph test_cat --from explore --to alert --trigger "danger_detected" --weight 0.6)
[ "$out" = "Added edge: explore --[danger_detected]--> alert" ] && pass 6 || fail 6 "got: $out"

# TC7 — list (datetime wildcard)
out=$(uv run main.py list)
echo "$out" | grep -qE "^test_cat    3 nodes, 2 edges    \(updated: [0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}\)$" \
  && pass 7 || fail 7 "got: $out"

# TC8 — show text (exact)
expected="Graph: test_cat
Description: (none)
Nodes: 3    Edges: 2

Nodes:
  [sleep] type=rest emotion=calm energy=low
          desc: Napping in sunbeam
          cues: eyes_closed, tail_wrapped, slow_breathing
  [explore] type=explore emotion=curious energy=medium
            desc: Roaming the alley
            cues: ears_forward, tail_up
  [alert] type=survival emotion=fearful energy=high
          desc: Ears up, scanning
          cues: (none)

Edges:
  sleep --[noise_nearby]--> explore    weight=0.8 cooldown=0
  explore --[danger_detected]--> alert    weight=0.6 cooldown=0"
out=$(uv run main.py show --graph test_cat)
[ "$out" = "$expected" ] && pass 8 || fail 8 "show text mismatch"

# TC9 — show mermaid (exact)
expected="stateDiagram-v2
    [*] --> sleep
    sleep --> explore : noise_nearby
    explore --> alert : danger_detected"
out=$(uv run main.py show --graph test_cat --format mermaid)
[ "$out" = "$expected" ] && pass 9 || fail 9 "show mermaid mismatch"

# TC10 — simulate (deterministic seed)
expected="Simulation of 'test_cat' (3 steps, seed=42):
  Step 1:  [sleep] Napping in sunbeam
  Step 2:  [explore] Roaming the alley  <-- via \"noise_nearby\"
  Step 3:  [alert] Ears up, scanning  <-- via \"danger_detected\""
out=$(uv run main.py simulate --graph test_cat --steps 3 --seed 42)
[ "$out" = "$expected" ] && pass 10 || fail 10 "simulate mismatch"

# TC11 — edit-node
out=$(uv run main.py edit-node --graph test_cat --id sleep --cues "eyes_closed,purring")
[ "$out" = "Updated node [sleep] in graph 'test_cat'" ] && pass 11 || fail 11 "got: $out"

# TC12 — remove-node
out=$(uv run main.py remove-node --graph test_cat --id alert)
[ "$out" = "Removed node [alert] and 1 connected edge(s) from graph 'test_cat'" ] && pass 12 || fail 12 "got: $out"

# TC13 — duplicate node (exit 1, stderr)
err=$(uv run main.py add-node --graph test_cat --id sleep --type rest 2>&1 >/dev/null || true)
[ "$err" = "Error: Node 'sleep' already exists in graph 'test_cat'." ] && pass 13 || fail 13 "stderr: $err"

# TC14 — nonexistent graph (exit 1, stderr)
err=$(uv run main.py show --graph nonexistent 2>&1 >/dev/null || true)
[ "$err" = "Error: Graph 'nonexistent' not found. Use 'uv run main.py list' to see available graphs." ] \
  && pass 14 || fail 14 "stderr: $err"

# TC15 — invalid --type (exit 2, stderr contains 'Invalid value')
err=$(uv run main.py add-node --graph test_cat --id flee --type invalid_type 2>&1 >/dev/null || true)
echo "$err" | grep -q "Invalid value" && pass 15 || fail 15 "stderr: $err"

# TC16 — invalid identifier (exit 2, exact stderr)
err=$(uv run main.py init --name "Bad-Name!" 2>&1 >/dev/null || true)
[ "$err" = "Error: 'Bad-Name!' is not a valid identifier. Use only lowercase letters, digits, and underscores." ] \
  && pass 16 || fail 16 "stderr: $err"

echo ""
echo "--- v2.0 New Features (TC17–TC28) ---"

# TC17 — template --list
out=$(uv run main.py template --list)
echo "$out" | grep -q "stray_cat" && pass 17 || fail 17 "got: $out"

# TC18 — template create
out=$(uv run main.py template --name stray_cat --as my_stray)
[ "$out" = "Created graph 'my_stray' from template 'stray_cat'" ] \
  && [ -f ~/.straygraph/graphs/my_stray.json ] \
  && pass 18 || fail 18 "got: $out"

# TC19 — show my_stray has 11 nodes 21 edges
out=$(uv run main.py show --graph my_stray)
echo "$out" | grep -q "Nodes: 11    Edges: 21" && pass 19 || fail 19 "got: $out"

# TC20 — duplicate template target
err=$(uv run main.py template --name stray_cat --as my_stray 2>&1 >/dev/null || true)
[ "$err" = "Error: Graph 'my_stray' already exists. Choose a different name or remove it first." ] \
  && pass 20 || fail 20 "stderr: $err"

# TC21 — nonexistent template
err=$(uv run main.py template --name nonexistent_template --as test2 2>&1 >/dev/null || true)
[ "$err" = "Error: Template 'nonexistent_template' not found. Use 'uv run main.py template --list' to see available templates." ] \
  && pass 21 || fail 21 "stderr: $err"

# TC22 — add-edge explore->sleep
out=$(uv run main.py add-edge --graph test_cat --from explore --to sleep --trigger "tired" --weight 0.5 --cooldown 2)
[ "$out" = "Added edge: explore --[tired]--> sleep" ] && pass 22 || fail 22 "got: $out"

# TC23 — edit-edge
out=$(uv run main.py edit-edge --graph test_cat --from sleep --to explore --weight 0.3)
[ "$out" = "Updated edge: sleep --[noise_nearby]--> explore in graph 'test_cat'" ] && pass 23 || fail 23 "got: $out"

# TC24 — show verifies weight changed
out=$(uv run main.py show --graph test_cat)
echo "$out" | grep -q "weight=0.3 cooldown=0" && pass 24 || fail 24 "got: $out"

# TC25 — edit-graph
out=$(uv run main.py edit-graph --graph test_cat --tags "urban,draft" --desc "A test alley cat")
[ "$out" = "Updated graph 'test_cat'" ] && pass 25 || fail 25 "got: $out"

# TC26 — show contains tags
out=$(uv run main.py show --graph test_cat)
echo "$out" | grep -q "Tags: urban, draft" \
  && echo "$out" | grep -q "Description: A test alley cat" \
  && pass 26 || fail 26 "got: $out"

# TC27 — list --tag draft
out=$(uv run main.py list --tag draft)
echo "$out" | grep -q "test_cat" && ! echo "$out" | grep -q "my_stray" && pass 27 || fail 27 "got: $out"

# TC28 — simulate with --context
out=$(uv run main.py simulate --graph test_cat --steps 4 --seed 42 --context "noise=loud")
echo "$out" | grep -q "Context: noise=loud" && pass 28 || fail 28 "got: $out"

echo ""
echo "Results: $PASS passed, $FAIL failed out of $((PASS+FAIL)) tests"
[ "$FAIL" -eq 0 ] && echo "ALL TESTS PASSED" && exit 0 || exit 1
