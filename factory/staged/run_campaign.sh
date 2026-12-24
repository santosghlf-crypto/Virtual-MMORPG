#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
OUT="${1:?provide a new output directory}"
if [[ -e "$OUT" ]]; then echo 'Use a new output directory.' >&2; exit 2; fi
mkdir -p "$OUT"; OUT="$(realpath "$OUT")"; touch "$OUT/.gdignore"
for sector in entrance lab_inked heavy; do
  factory/staged/run.sh "factory/staged/$sector.json" "$OUT/$sector"
done
python3 factory/pack_campaign.py "$OUT/SCP_Complexo_C07.vcampaign" 'SCP | Complexo de Pesquisa C-07' "$OUT/entrance/01_Entrada_Seguranca.vscene" "$OUT/lab_inked/02_Laboratorio_C07.vscene" "$OUT/heavy/03_Contencao_Pesada.vscene"
export XDG_DATA_HOME="$OUT/.test-data" XDG_CONFIG_HOME="$OUT/.test-config" XDG_CACHE_HOME="$OUT/.test-cache"
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
timeout 180s godot --headless --path . --script res://factory/staged/validate_campaign.gd -- "$OUT/SCP_Complexo_C07.vcampaign" 2>&1 | tee "$OUT/campaign.log"
grep -Fq 'STAGED CAMPAIGN PASS:' "$OUT/campaign.log"
! grep -Eq 'SCRIPT ERROR|ERROR:' "$OUT/campaign.log"
