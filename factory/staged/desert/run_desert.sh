#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
OUT="${1:?provide a fresh output directory}"; [[ ! -e "$OUT" ]] || { echo 'Use a fresh output directory'; exit 2; }
mkdir -p "$OUT"; OUT="$(realpath "$OUT")"; touch "$OUT/.gdignore"
BLENDER_BIN="${BLENDER_BIN:-blender}"; GODOT_BIN="${GODOT_BIN:-godot}"
python3 factory/staged/desert/design.py
python3 -m unittest discover -s factory/staged -p 'test_*.py'
for kind in bench console locker; do
  "$BLENDER_BIN" --background --python-exit-code 1 --python factory/staged/studio/brush_cube.py -- "$OUT/neutral" "$kind" > "$OUT/brush-$kind.log" 2>&1
  grep -q 'BRUSHSTROKE SIX FACE PASS' "$OUT/brush-$kind.log"
done
python3 factory/staged/desert/author_desert.py "$OUT/art" "$OUT/neutral"
export XDG_DATA_HOME="$OUT/.test-data" XDG_CONFIG_HOME="$OUT/.test-config" XDG_CACHE_HOME="$OUT/.test-cache"
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
"$GODOT_BIN" --headless --editor --path . --import > "$OUT/editor.log" 2>&1
for sector in exterior interior; do
  python3 factory/staged/desert/prepare_desert.py "factory/staged/desert/$sector.json" "$OUT/$sector"
  cp "$OUT/art/atlases/studio_dune_"*.png "$OUT/$sector/"
  "$BLENDER_BIN" --background --python-exit-code 1 --python factory/staged/desert/build_desert.py -- "$OUT/$sector" > "$OUT/$sector/blender.log" 2>&1
  mkdir -p "$OUT/$sector/testdata"
  XDG_DATA_HOME="$OUT/$sector/testdata" timeout 120s "$GODOT_BIN" --headless --path . --script res://factory/staged/validate.gd -- "$OUT/$sector" 2>&1 | tee "$OUT/$sector/godot.log"
done
python3 factory/pack_campaign.py "$OUT/Entreposto_das_Dunas.vcampaign" 'Entreposto das Dunas' "$OUT/exterior/01_Entreposto_Dunas.vscene" "$OUT/interior/02_Camara_das_Aguas.vscene"
mkdir -p "$OUT/campaign-data" "$OUT/capture-data"
XDG_DATA_HOME="$OUT/campaign-data" timeout 180s "$GODOT_BIN" --headless --path . --script res://factory/staged/desert/validate_campaign.gd -- "$OUT/Entreposto_das_Dunas.vcampaign" 2>&1 | tee "$OUT/campaign46.log"
LIBGL_ALWAYS_SOFTWARE=1 XDG_DATA_HOME="$OUT/capture-data" xvfb-run -a -s '-screen 0 1280x960x24 -nolisten tcp' timeout 180s "$GODOT_BIN" --path . --display-driver x11 --rendering-method gl_compatibility --audio-driver Dummy --script res://factory/staged/desert/capture.gd -- "$OUT" 2>&1 | tee "$OUT/actual_render.log"
python3 factory/staged/desert/verify_desert.py "$OUT"
