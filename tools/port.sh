#!/usr/bin/env bash
# Translate, explore and build locally from your own disc. Everything it writes stays in local/.
# usage: tools/port.sh IMAGE.iso [port.sh options, e.g. --frames 7200 --press 900:start]
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
image=$(realpath "$1"); shift
backend="$root/local/backend"
python3 -I "$root/tools/disc.py" "$image" --backend "$backend" > "$root/local/disc.json"
for name in $(compgen -e | grep '^PS2_' | grep -vx PS2_JOBS || true); do unset "$name"; done
export PS2_JOBS="${PS2_JOBS:-6}"
cd "$backend"
exec bash scripts/port.sh wangan-midnight "$image" --native-only "$@"
