#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
OUT="${1:?fresh output directory required}"; [[ ! -e "$OUT" ]] || { echo 'Use a fresh directory'; exit 2; }
mkdir -p "$OUT"; OUT="$(realpath "$OUT")"; touch "$OUT/.gdignore"
BLENDER_BIN="${BLENDER_BIN:-blender}"; GODOT_BIN="${GODOT_BIN:-godot}"
python3 factory/staged/nexus_neon/design_neon.py
python3 factory/staged/nexus_neon/prepare_neon.py "$OUT"
"$BLENDER_BIN" --background --python-exit-code 1 --python factory/staged/nexus_neon/build_neon.py -- "$OUT" > "$OUT/blender.log" 2>&1
export XDG_DATA_HOME="$OUT/testdata" XDG_CACHE_HOME="$OUT/cache" XDG_CONFIG_HOME="$OUT/config"
mkdir -p "$XDG_DATA_HOME" "$XDG_CACHE_HOME" "$XDG_CONFIG_HOME" "$OUT/campaign-data" "$OUT/capture-data"
"$GODOT_BIN" --headless --editor --path . --import > "$OUT/editor.log" 2>&1
timeout 120s "$GODOT_BIN" --headless --path . --script res://factory/staged/validate.gd -- "$OUT" 2>&1 | tee "$OUT/godot.log"
python3 factory/pack_campaign.py "$OUT/Nexus_Distrito_Neon.vcampaign" 'Nexus | Distrito Neon' "$OUT/Nexus_Distrito_Neon.vscene"
XDG_DATA_HOME="$OUT/campaign-data" timeout 120s "$GODOT_BIN" --headless --path . --script res://factory/staged/nexus_neon/validate_neon_campaign.gd -- "$OUT/Nexus_Distrito_Neon.vcampaign" 2>&1 | tee "$OUT/campaign46.log"
LIBGL_ALWAYS_SOFTWARE=1 XDG_DATA_HOME="$OUT/capture-data" xvfb-run -a -s '-screen 0 1560x1200x24 -nolisten tcp' timeout 180s "$GODOT_BIN" --path . --display-driver x11 --rendering-method gl_compatibility --audio-driver Dummy --script res://factory/staged/nexus_neon/capture_neon.gd -- "$OUT" 2>&1 | tee "$OUT/actual_render.log"
python3 factory/staged/nexus_neon/verify_neon.py "$OUT"
