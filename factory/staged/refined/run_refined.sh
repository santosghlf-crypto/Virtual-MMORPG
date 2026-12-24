#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
STUDIO="${1:?verified Studio Art artifact directory}"; OUT="${2:?fresh output directory}"; [[ ! -e "$OUT" ]] || { echo 'Use a fresh output directory'; exit 2; }
mkdir -p "$OUT"; OUT="$(realpath "$OUT")"; touch "$OUT/.gdignore"
python3 -m unittest discover -s factory/staged -p 'test_*.py'
python3 factory/staged/create_refined_blueprints.py
python3 factory/staged/refined/extract_studio_atlas.py "$STUDIO" "$OUT/approved_atlases"
export XDG_DATA_HOME="$OUT/.test-data" XDG_CONFIG_HOME="$OUT/.test-config" XDG_CACHE_HOME="$OUT/.test-cache"
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
godot --headless --editor --path . --import > "$OUT/editor.log" 2>&1
for sector in entrance lab_inked heavy; do
  python3 factory/staged/prepare.py "factory/staged/${sector}_refined.json" "$OUT/$sector"
  cp "$OUT/approved_atlases/"*.png "$OUT/$sector/"
  blender --background --python-exit-code 1 --python factory/staged/blender_build.py -- "$OUT/$sector" > "$OUT/$sector/blender.log" 2>&1
  mkdir -p "$OUT/$sector/testdata"
  XDG_DATA_HOME="$OUT/$sector/testdata" timeout 120s godot --headless --path . --script res://factory/staged/validate.gd -- "$OUT/$sector" 2>&1 | tee "$OUT/$sector/godot.log"
  python3 factory/staged/verify.py "$OUT/$sector"
done
python3 factory/pack_campaign.py "$OUT/SCP_Complexo_C07_Refinado.vcampaign" 'SCP | Complexo C-07 Refinado' "$OUT/entrance/01_Entrada_Seguranca_Refinado.vscene" "$OUT/lab_inked/02_Laboratorio_C07_Refinado.vscene" "$OUT/heavy/03_Contencao_Pesada_Refinado.vscene"
mkdir -p "$OUT/campaign-data" "$OUT/capture-data"
XDG_DATA_HOME="$OUT/campaign-data" timeout 180s godot --headless --path . --script res://factory/staged/validate_campaign.gd -- "$OUT/SCP_Complexo_C07_Refinado.vcampaign" 2>&1 | tee "$OUT/campaign46.log"
LIBGL_ALWAYS_SOFTWARE=1 XDG_DATA_HOME="$OUT/capture-data" xvfb-run -a -s '-screen 0 1280x960x24 -nolisten tcp' timeout 180s godot --path . --display-driver x11 --rendering-method gl_compatibility --audio-driver Dummy --script res://factory/staged/refined/capture_complex.gd -- "$OUT" 2>&1 | tee "$OUT/complex_render.log"
python3 factory/staged/refined/verify_refined.py "$OUT" "$OUT/approved_atlases"
