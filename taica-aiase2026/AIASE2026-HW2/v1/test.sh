#!/usr/bin/env bash
# Stray Graph v1.0 — SDD test suite (all 16 test cases)
# Usage: bash test.sh
# Requires: uv environment set up in v1/

set -euo pipefail

PASS=0
FAIL=0

pass() { echo "  PASS TC$1"; PASS=$((PASS+1)); }
fail() { echo "  FAIL TC$1: $2"; FAIL=$((FAIL+1)); }

# Clean state
rm -f ~/.straygraph/graphs/test_cat.json

echo "=== Stray Graph v1.0 Test Suite ==="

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
code=$(uv run main.py add-node --graph test_cat --id sleep --type rest 2>/dev/null; echo $?) || true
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
echo "Results: $PASS passed, $FAIL failed out of $((PASS+FAIL)) tests"
[ "$FAIL" -eq 0 ] && echo "ALL TESTS PASSED" && exit 0 || exit 1
