#!/usr/bin/env bash
# Run one Gazebo + bridge + dashboard stack, isolated from stale/repeated servers.
set -eo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROVER="${1:-$ROOT/../LUNA_BOT_Rover}"
BASE="${2:-$ROOT/../luna_south_pole_world}"
MODE="${3:-low_sun}"
[[ "$MODE" == "low_sun" || "$MODE" == "dark" ]] || { echo 'Choose low_sun or dark'; exit 2; }
CACHE="$HOME/.cache/luna_bot";mkdir -p "$CACHE";exec 9>"$CACHE/run.lock"
flock -n 9 || { echo 'Another isolated LUNA session is running. Stop it first.';exit 1; }
[[ -f "$ROVER/launch_luna_rover.sh" && -f "$BASE/worlds/luna_south_pole.sdf" ]] || { echo 'Missing V2 rover or lunar world';exit 1; }
source /opt/ros/humble/setup.bash
ros2 pkg prefix rosbridge_server >/dev/null || { echo 'Install ros-humble-rosbridge-suite first';exit 1; }
python3 - <<'PY'
import socket
for p in [8080,9090]:
 s=socket.socket()
 try:s.bind(('127.0.0.1',p))
 except OSError:raise SystemExit(f'Port {p} busy. Stop the old dashboard/rosbridge first.')
 finally:s.close()
PY
export GZ_PARTITION="luna_${UID}_$(date +%s)_$$"
export ROS_DOMAIN_ID=$((40+RANDOM%60))
SESSION="$CACHE/$GZ_PARTITION";mkdir -p "$SESSION"
printf 'export GZ_PARTITION=%q\nexport ROS_DOMAIN_ID=%q\n' "$GZ_PARTITION" "$ROS_DOMAIN_ID" > "$CACHE/session.env"
printf 'Logs: %s\nGazebo partition: %s\nROS domain: %s\n' "$SESSION" "$GZ_PARTITION" "$ROS_DOMAIN_ID"
G="";B="";D=""
cleanup(){
 for p in "$D" "$B" "$G";do [[ -z "$p" ]] || kill -INT -- "-$p" 2>/dev/null || true;done
 sleep 1
 for p in "$D" "$B" "$G";do [[ -z "$p" ]] || kill -TERM -- "-$p" 2>/dev/null || true;done
 wait 2>/dev/null || true
 echo "LUNA session stopped."
}
trap cleanup EXIT
trap 'exit 130' INT TERM
setsid bash "$ROVER/launch_luna_rover.sh" "$BASE" "$MODE" >"$SESSION/gazebo.log" 2>&1 9>&- & G=$!
WORLD=luna_south_pole;[[ "$MODE" == dark ]] && WORLD=luna_south_pole_dark
for i in $(seq 1 35);do
 kill -0 "$G" 2>/dev/null || { tail -40 "$SESSION/gazebo.log";exit 1; }
 if timeout 3 gz service -l 2>/dev/null | grep -q "/world/$WORLD/control";then break;fi
 sleep 1
done
if ! timeout 4 gz service -l | grep -q "/world/$WORLD/control"; then echo 'Gazebo world service unavailable; inspect logs';exit 1;fi
setsid bash "$ROVER/start_ros.sh" >"$SESSION/ros_gz.log" 2>&1 9>&- & B=$!
sleep 3
kill -0 "$B" 2>/dev/null || { tail -40 "$SESSION/ros_gz.log";exit 1; }
setsid bash "$ROOT/launch_dashboard.sh" >"$SESSION/dashboard.log" 2>&1 9>&- & D=$!
if ! python3 - "$D" <<'PY'
import os
import socket
import sys
import time
from urllib.request import ProxyHandler, build_opener

pid = int(sys.argv[1])
http = build_opener(ProxyHandler({}))
deadline = time.monotonic() + 30
while time.monotonic() < deadline:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        break
    try:
        with http.open('http://127.0.0.1:8080/', timeout=1) as page:
            if page.status != 200:
                continue
        with socket.create_connection(('127.0.0.1', 9090), timeout=1):
            sys.exit(0)
    except OSError:
        time.sleep(.25)
sys.exit(1)
PY
then
    echo 'The dashboard or rosbridge did not become ready. Recent dashboard log:'
    tail -40 "$SESSION/dashboard.log"
    exit 1
fi
echo 'Open http://127.0.0.1:8080 in your browser.'
echo 'Press Ctrl+C here once to shut down this complete session.'
wait -n "$G" "$B" "$D"
