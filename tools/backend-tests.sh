#!/usr/bin/env bash
# Build and run the backend's own tests for the patches in this stack: the IOP threads, the controller path and the mixing of two fields, no game needed.
# usage: tools/backend-tests.sh, after tools/port.sh. A test that is missing, does not build or fails ends the script with an error.
set -euo pipefail
build=$(cd "$(dirname "$0")/.." && pwd)/local/backend/build
runtime=$(find "$build" -maxdepth 1 -type d -name 'runtime-native-*' ! -name '*.lock' | head -1)
game=$build/native-wangan-midnight
[ -n "$runtime" ] && [ -d "$game" ] || { echo "no build found: run tools/port.sh first" >&2; exit 1; }
ninja -C "$runtime" "-j${PS2_JOBS:-4}" ps2thbasetest > /dev/null || { echo "ps2thbasetest did not build" >&2; exit 1; }
ninja -C "$game" "-j${PS2_JOBS:-4}" ps2padtest > /dev/null || { echo "ps2padtest did not build" >&2; exit 1; }
ninja -C "$game" "-j${PS2_JOBS:-4}" ps2fieldmotiontest > /dev/null || { echo "ps2fieldmotiontest did not build" >&2; exit 1; }
run() {
  local name=$1 out; shift
  if out=$(env SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy "$@" 2>&1); then echo "$name: passed"; else echo "$name: FAILED"; echo "$out" | tail -15; exit 1; fi
}
run "IOP threads" "$runtime/ps2thbasetest"
run "controller" "$game/ps2padtest"
run "controller, racing triggers" PS2_PAD_PROFILE=racing-triggers "$game/ps2padtest"
run "pedal range" PS2_PAD_PROFILE=racing-triggers PS2_PAD_PEDAL_RANGE=40-200,60-255 "$game/ps2padtest"
run "mixing of two fields" "$game/ps2fieldmotiontest"
