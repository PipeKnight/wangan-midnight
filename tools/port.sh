#!/usr/bin/env bash
# Translate, explore and build locally from your own disc. Everything it writes stays in local/.
# usage: tools/port.sh IMAGE.iso [port.sh options, e.g. --frames 7200 --press 900:start]
# It builds for this PC: AVX2, SSE4.1 or SSE2. PS2_SIMD=avx2, sse4.1 or sse2 forces one.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
image=$(realpath "$1"); shift
backend="$root/local/backend"
python3 -I "$root/tools/inspect_disc.py" "$image" --backend "$backend" > "$root/local/disc.json"
for name in $(compgen -e | grep '^PS2_' | grep -vxE 'PS2_(JOBS|SIMD)' || true); do unset "$name"; done
export PS2_JOBS="${PS2_JOBS:-6}"
cd "$backend"
exec bash scripts/port.sh wangan-midnight "$image" --native-only "$@"
