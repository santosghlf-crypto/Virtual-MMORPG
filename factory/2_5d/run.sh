#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
BLUEPRINT="${1:?path to scene blueprint}";OUT="${2:?fresh output directory}"
[[ ! -e "$OUT" ]] || { echo "Use a fresh output directory"; exit 2; }
mkdir -p "$OUT"; OUT="$(realpath "$OUT")"; touch "$OUT/.gdignore"
BLENDER_BIN="${BLENDER_BIN:-blender}"
export BLENDER_USER_RESOURCES="$OUT/blender-user";mkdir -p "$BLENDER_USER_RESOURCES"
python3 factory/2_5d/test_factory.py
python3 factory/2_5d/compile_blueprint.py "$BLUEPRINT" "$OUT"
"$BLENDER_BIN" --background --factory-startup --python-exit-code 1 --python factory/2_5d/render_cycles.py -- "$OUT" > "$OUT/render.log" 2>&1
python3 factory/2_5d/package_map.py "$OUT"
python3 factory/2_5d/verify_map.py "$OUT"
node factory/2_5d/test_player.cjs "$OUT"
