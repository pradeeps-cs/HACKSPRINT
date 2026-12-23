#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
M="$ROOT/luna_south_pole_world/models/luna_south_pole_terrain/meshes"
if [[ ! -f "$M/terrain.obj" || ! -f "$M/terrain_collision.obj" || ! -f "$M/regolith.png" ]]; then
  echo "Generating deterministic lunar terrain assets..."
  python3 "$ROOT/luna_south_pole_world/scripts/generate_terrain.py"
fi
exec bash "$ROOT/LUNA_Mission_Control/run_luna_isolated.sh" "$ROOT/LUNA_BOT_Rover" "$ROOT/luna_south_pole_world" "${1:-low_sun}"
