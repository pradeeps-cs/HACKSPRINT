#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export GZ_SIM_RESOURCE_PATH="$ROOT/models${GZ_SIM_RESOURCE_PATH:+:$GZ_SIM_RESOURCE_PATH}"
mode="${1:-low_sun}"
if [[ $# -gt 0 ]]; then shift; fi
case "$mode" in
 low_sun) world="luna_south_pole.sdf";;
 dark) world="luna_south_pole_dark.sdf";;
 *) echo "Usage: $0 [low_sun|dark] [extra Gazebo arguments]" >&2; exit 2;;
esac
if ! command -v gz >/dev/null 2>&1; then echo 'Gazebo Sim Harmonic is required. Install ROS 2 Jazzy and ros-jazzy-ros-gz on Ubuntu 24.04, or use a supported Gazebo installation.' >&2; exit 127; fi
exec gz sim -r "$ROOT/worlds/$world" "$@"
