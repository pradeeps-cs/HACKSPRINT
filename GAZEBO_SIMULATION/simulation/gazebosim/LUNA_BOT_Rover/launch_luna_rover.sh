#!/usr/bin/env bash
set -e
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BASE="${1:-$ROOT/../luna_south_pole_world}"
MODE="${2:-low_sun}"
command -v gz >/dev/null || { echo 'Gazebo Harmonic was not found'; exit 1; }
if [[ "$MODE" == flat ]]; then
    export GZ_SIM_RESOURCE_PATH="$ROOT/models${GZ_SIM_RESOURCE_PATH:+:$GZ_SIM_RESOURCE_PATH}"
    exec gz sim -r "$ROOT/flat_test.sdf"
fi
case "$MODE" in low_sun) WORLD=luna_south_pole.sdf;; dark) WORLD=luna_south_pole_dark.sdf;; *) echo 'Mode must be low_sun, dark or flat';exit 2;; esac
[[ -f "$BASE/worlds/$WORLD" ]] || { echo "Cannot find original environment at $BASE"; exit 2; }
# Gazebo resolves resources relative to the files that request them. Use an
# absolute search root even when the caller passes ../luna_south_pole_world.
BASE="$(cd -- "$BASE" && pwd -P)"
export GZ_SIM_RESOURCE_PATH="$ROOT/models:$BASE/models${GZ_SIM_RESOURCE_PATH:+:$GZ_SIM_RESOURCE_PATH}"
python3 "$ROOT/prepare_world.py" "$BASE" "$WORLD" "$ROOT/active_lunar_world.sdf"
exec gz sim -r "$ROOT/active_lunar_world.sdf"
