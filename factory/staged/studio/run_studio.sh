#!/usr/bin/env bash
# Pinned Blender Studio extension + Inkscape to a playable comparison VSCENE.
set -euo pipefail
cd "$(dirname "$0")/../../.."
OUT="${1:?provide a fresh output directory}"; [[ ! -e "$OUT" ]] || { echo 'Use a fresh output directory'; exit 2; }
mkdir -p "$OUT"; OUT="$(realpath "$OUT")"; touch "$OUT/.gdignore"
BLENDER_BIN="${BLENDER_BIN:-blender}"; GODOT_BIN="${GODOT_BIN:-godot}"
python3 -m unittest discover -s factory/staged -p 'test_*.py'
python3 factory/staged/studio/author_atlas.py "$OUT/art"
for kind in bench console locker; do
  "$BLENDER_BIN" --background --python-exit-code 1 --python factory/staged/studio/brush_cube.py -- "$OUT/art" "$kind" > "$OUT/brush-$kind.log" 2>&1
  grep -q 'BRUSHSTROKE SIX FACE PASS' "$OUT/brush-$kind.log"
done
python3 factory/staged/prepare.py factory/staged/studio/compare.json "$OUT/scene"
python3 factory/staged/studio/blend_atlas.py "$OUT/art" "$OUT/scene"
"$BLENDER_BIN" --background --python-exit-code 1 --python factory/staged/blender_build.py -- "$OUT/scene" > "$OUT/scene/blender.log" 2>&1
export XDG_DATA_HOME="$OUT/.test-data" XDG_CONFIG_HOME="$OUT/.test-config" XDG_CACHE_HOME="$OUT/.test-cache"
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
"$GODOT_BIN" --headless --editor --path . --import > "$OUT/scene/editor.log" 2>&1
timeout 90s "$GODOT_BIN" --headless --path . --script res://factory/staged/validate.gd -- "$OUT/scene" 2>&1 | tee "$OUT/scene/godot.log"
LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a -s '-screen 0 1280x960x24 -nolisten tcp' timeout 120s "$GODOT_BIN" --path . --display-driver x11 --rendering-method gl_compatibility --audio-driver Dummy --script res://factory/staged/studio/capture.gd -- "$OUT/scene" 2>&1 | tee "$OUT/scene/capture.log"
python3 factory/staged/studio/verify_studio.py "$OUT/scene"
