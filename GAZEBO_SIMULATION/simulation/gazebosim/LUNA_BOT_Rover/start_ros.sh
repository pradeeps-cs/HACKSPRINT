#!/usr/bin/env bash
set -e
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source /opt/ros/humble/setup.bash
PARAMS="$(mktemp --suffix=.yaml)"
RP=""
BP=""
cleanup() {
    [[ -z "$RP" ]] || kill "$RP" 2>/dev/null || true
    [[ -z "$BP" ]] || kill "$BP" 2>/dev/null || true
    rm -f "$PARAMS"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
python3 - "$ROOT" "$PARAMS" <<'PY'
from pathlib import Path
import sys,json
root=Path(sys.argv[1])
desc=(root/'luna_rover.urdf').read_text().replace('__MODEL_DIR__',(root/'models/luna_rover').as_uri())
Path(sys.argv[2]).write_text(json.dumps({'robot_state_publisher':{'ros__parameters':{'use_sim_time':True,'robot_description':desc}}}))
PY
ros2 run robot_state_publisher robot_state_publisher --ros-args --params-file "$PARAMS" &
RP=$!
ros2 run ros_gz_bridge parameter_bridge --ros-args -p "config_file:=$ROOT/bridge.yaml" &
BP=$!
wait -n "$RP" "$BP"
