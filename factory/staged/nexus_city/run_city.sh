#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
OUT="${1:?fresh output directory}"; [[ ! -e "$OUT" ]] || { echo 'Use fresh output directory'; exit 2; }
mkdir -p "$OUT"; OUT="$(realpath "$OUT")"; touch "$OUT/.gdignore"
BLENDER_BIN="${BLENDER_BIN:-blender}"; GODOT_BIN="${GODOT_BIN:-godot}"
python3 factory/staged/nexus_city/design_city.py
python3 -m unittest discover -s factory/staged -p 'test_*.py'
python3 factory/staged/nexus_city/test_city.py
for kind in bench console locker; do
 "$BLENDER_BIN" --background --python-exit-code 1 --python factory/staged/studio/brush_cube.py -- "$OUT/neutral" "$kind" > "$OUT/brush-$kind.log" 2>&1
 grep -q 'BRUSHSTROKE SIX FACE PASS' "$OUT/brush-$kind.log"
done
python3 factory/staged/nexus/author.py "$OUT/art" "$OUT/neutral"
export XDG_DATA_HOME="$OUT/data" XDG_CONFIG_HOME="$OUT/config" XDG_CACHE_HOME="$OUT/cache"
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
"$GODOT_BIN" --headless --editor --path . --import > "$OUT/editor.log" 2>&1
for sector in port market corp industry; do
 python3 factory/staged/nexus_city/prepare_city.py "factory/staged/nexus_city/$sector.json" "$OUT/$sector"
 cp "$OUT/art/atlases/studio_nexus_"*.png "$OUT/$sector/"
 "$BLENDER_BIN" --background --python-exit-code 1 --python factory/staged/nexus_city/build_city.py -- "$OUT/$sector" > "$OUT/$sector/blender.log" 2>&1
 mkdir -p "$OUT/$sector/testdata"
 XDG_DATA_HOME="$OUT/$sector/testdata" timeout 120s "$GODOT_BIN" --headless --path . --script res://factory/staged/validate.gd -- "$OUT/$sector" 2>&1 | tee "$OUT/$sector/godot.log"
done
python3 factory/pack_campaign.py "$OUT/Nexus_Cidade_Aberta.vcampaign" 'Nexus | Cidade Aberta' "$OUT/port/01_Avenida_Orbital.vscene" "$OUT/market/02_Distrito_Metropolitano.vscene" "$OUT/corp/03_Centro_Intergalactico.vscene" "$OUT/industry/04_Vias_Industriais.vscene"
mkdir -p "$OUT/campaign-data" "$OUT/capture-data"
XDG_DATA_HOME="$OUT/campaign-data" timeout 180s "$GODOT_BIN" --headless --path . --script res://factory/staged/nexus_city/validate_campaign.gd -- "$OUT/Nexus_Cidade_Aberta.vcampaign" 2>&1 | tee "$OUT/campaign46.log"
LIBGL_ALWAYS_SOFTWARE=1 XDG_DATA_HOME="$OUT/capture-data" xvfb-run -a -s '-screen 0 1280x960x24 -nolisten tcp' timeout 180s "$GODOT_BIN" --path . --display-driver x11 --rendering-method gl_compatibility --audio-driver Dummy --script res://factory/staged/nexus_city/capture_city.gd -- "$OUT" 2>&1 | tee "$OUT/actual_render.log"
python3 factory/staged/nexus_city/verify_city.py "$OUT"
