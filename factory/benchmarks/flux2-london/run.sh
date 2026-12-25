#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
WORK="${RUNNER_TEMP:-/tmp}/flux-london-work"
OUT="${RUNNER_TEMP:-/tmp}/flux-london-result"
mkdir -p "$WORK" "$OUT"
df -h "$WORK" | tee "$OUT/disk.txt"
free -m | tee "$OUT/memory.txt"
lscpu > "$OUT/cpu.txt"
fetch() {
  local url="$1" path="$2" sum="$3"
  if [[ ! -s "$path" ]] || ! echo "$sum  $path" | sha256sum -c --status; then
    curl --fail --location --retry 2 --retry-delay 3 --connect-timeout 30 --max-time 900 --silent --show-error "$url" -o "$path.tmp"
    echo "$sum  $path.tmp" | sha256sum --check --strict
    mv "$path.tmp" "$path"
  fi
}
fetch 'https://github.com/leejet/stable-diffusion.cpp/releases/download/master-1307-0a45f1e/sd-master-0a45f1e-bin-Linux-Ubuntu-24.04-x86_64.zip' "$WORK/runtime.zip" f260e334c67355a7b40f97121d188c55a683cdb94571ff79c7d8b64293bf99d1
unzip -qo "$WORK/runtime.zip" -d "$WORK/runtime"
CLI="$(find "$WORK/runtime" -type f -name sd-cli -print -quit)"
test -n "$CLI"; chmod +x "$CLI"
export LD_LIBRARY_PATH="$(dirname "$CLI"):$WORK/runtime/lib:$WORK/runtime:${LD_LIBRARY_PATH:-}"
"$CLI" --help > "$OUT/cli_help.txt" 2>&1 || true
fetch 'https://huggingface.co/leejet/FLUX.2-klein-4B-GGUF/resolve/main/flux-2-klein-4b-Q4_0.gguf' "$WORK/flux.gguf" d1023499ef3f2f82ff7c50e6778495195c1b6cc34835741778868428111f9ff4
fetch 'https://huggingface.co/unsloth/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf' "$WORK/qwen.gguf" f6f851777709861056efcdad3af01da38b31223a3ba26e61a4f8bf3a2195813a
fetch 'https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files/vae/flux2-vae.safetensors' "$WORK/vae.safetensors" 868fe7b343cc8f3a19dbcfcafbc3d5f888802be3f89bd81b65b3621a066ce8f3
sha256sum "$WORK/"{flux.gguf,qwen.gguf,vae.safetensors} > "$OUT/weights.sha256"
cp "$DIR/prompt.txt" "$OUT/prompt.txt"
echo 'Starting actual local FLUX.2 inference (CPU only, no inference API)'
/usr/bin/time -v -o "$OUT/inference_time.txt" timeout 32m "$CLI" \
  --diffusion-model "$WORK/flux.gguf" --llm "$WORK/qwen.gguf" --vae "$WORK/vae.safetensors" \
  --threads 4 --cfg-scale 1.0 --sampling-method euler --steps 4 --width 1024 --height 768 --seed 241225 \
  --vae-tiling --rng cpu --prompt "$(cat "$DIR/prompt.txt")" --output "$OUT/london.png" 2>&1 | tee "$OUT/inference.log"
cat "$OUT/inference_time.txt"
python3 "$DIR/verify.py" "$OUT"
