#!/usr/bin/env bash
# Produce a fresh artifact from an authored blueprint; refuse stale output.
set -euo pipefail
cd "$(dirname "$0")/../.."
BLUEPRINT="${1:-factory/staged/lab.json}"
OUT="${2:?pass a NEW output directory}"
if [[ -e "$OUT" ]]; then echo 'Use a new output directory for provenance.' >&2; exit 2; fi
mkdir -p "$OUT"; OUT="$(realpath "$OUT")"
# Avoid Godot walking large output folders when inside project.
touch "$OUT/.gdignore"
python3 -m unittest discover -s factory/staged -p 'test_*.py'
python3 factory/staged/prepare.py "$BLUEPRINT" "$OUT"
blender --background --python-exit-code 1 --python factory/staged/blender_build.py -- "$OUT" 2>&1 | tee "$OUT/blender.log"
# Isolate test save data and editor preferences from a user's existing tabletop library.
export XDG_DATA_HOME="$OUT/.test-data" XDG_CONFIG_HOME="$OUT/.test-config" XDG_CACHE_HOME="$OUT/.test-cache"
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
godot --headless --editor --path . --import > "$OUT/editor.log" 2>&1
timeout 120s godot --headless --path . --script res://factory/staged/validate.gd -- "$OUT" 2>&1 | tee "$OUT/godot.log"
python3 factory/staged/verify.py "$OUT"
