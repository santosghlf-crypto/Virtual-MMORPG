#!/usr/bin/env bash
set -euo pipefail
REF="$(realpath "${1:?verified factory output}")"
ART="$(realpath "${2:?AI artwork PNG}")"
CAL="$(realpath "${3:?reviewed calibration JSON}")"
OUT="$(realpath -m "${4:?fresh output directory}")"
cd "$(dirname "$0")"
python3 test_hybrid_art.py
python3 hybrid_art.py "$REF" "$ART" "$CAL" "$OUT"
python3 package_map.py "$OUT"
python3 verify_map.py "$OUT"
node test_player.cjs "$OUT"
