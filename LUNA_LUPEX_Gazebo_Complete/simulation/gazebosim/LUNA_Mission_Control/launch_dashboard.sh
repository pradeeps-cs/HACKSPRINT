#!/usr/bin/env bash
set -e
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source /opt/ros/humble/setup.bash
if ! ros2 pkg prefix rosbridge_server >/dev/null 2>&1; then
  echo "ROS WebSocket bridge missing. Install ros-humble-rosbridge-suite, then try again."
  exit 2
fi
python3 -c 'import numpy,rclpy,PIL.Image' || { echo 'Install rclpy, python3-numpy and python3-pil'; exit 2; }
cd "$ROOT"
N="" B="" W=""
cleanup(){ for p in "$N" "$B" "$W"; do [[ -z "$p" ]] || kill "$p" 2>/dev/null || true; done; }
trap cleanup EXIT
trap 'exit 130' INT TERM
python3 mission_node.py & N=$!
ros2 launch rosbridge_server rosbridge_websocket_launch.xml address:=127.0.0.1 port:=9090 & B=$!
python3 dashboard.py & W=$!
echo 'Open http://127.0.0.1:8080 in your browser. Keep this terminal running.'
wait -n "$N" "$B" "$W"
