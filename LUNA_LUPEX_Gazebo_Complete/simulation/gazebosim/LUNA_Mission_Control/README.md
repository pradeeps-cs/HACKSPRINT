> **Packaged simulation** — Follow [the main README](../README.md) for launch and dependencies. The historical installer instructions below refer to separate archives.

# LUNA BOT Stability Update
The recording shows visual jitter, but does not prove a physics teleport or its cause. Alternating positions after pausing are inconsistent with normal route following; duplicate Gazebo publishers, stale ROS controllers, camera tracking or rendering are possible. This patch isolates transport and control, smooths route tracking and stops command generation when simulation time stalls. It cannot guarantee elimination of graphics/physics issues without live testing.

## Install
Stop the old dashboard and ROS/Gazebo terminals with Ctrl+C. Close old Gazebo windows. If uncertain what remains, inspect: `pgrep -af 'gz sim|gz-sim|parameter_bridge|mission_node.py|rosbridge_websocket'`. Do not kill unrelated processes.
```bash
cd ~/Downloads
unzip LUNA_Stability_Update.zip
cd LUNA_Stability_Update
bash install_stability.sh
cd ~/Downloads/LUNA_Mission_Control
bash run_luna_isolated.sh
```
Do not start the old three scripts separately. This starts all three stacks once in a fresh Gazebo partition, private ROS domain, with a session lock and group shutdown. Existing region samples are preserved, older dashboard and original SDF backed up. Uses original lunar terrain and V2 drill/suspension. Open http://127.0.0.1:8080 and test at 1x. Press Ctrl+C in this terminal to stop all its children. Logs shown in terminal at launch, or inspect ~/.cache/luna_bot.

## Movement changes
- Keep planned A*/Dijkstra route; monotonic waypoint progression with up to 1m obstacle-checked lookahead. Hysteresis prevents rapid switch between stop/turn/forward. Rate-limit linear/angular speed in simulation time, slow near goal, stop when no progress. DiffDrive angular acceleration limited to 0.65 rad/s².
- If /clock ceases advancing (including Gazebo Pause), publish zero cmd_vel, stop drill spin and hold drill feed, hold route and resume once sim clock and sensor data return. If browser heartbeat lost, abort rather than automatically resume. Duplicate /cmd_vel /odom /clock publishers -> halt. 
- Sample regions and sampling workflow retained.
- Unique GZ_PARTITION separates this world's topics from any old default Gazebo simulator. A ROS domain separates its node graph from older command publishers. This does not terminate old processes; close them to release GPU/CPU resources.
## Diagnostic
With the isolated session running, pause Gazebo, open another terminal:
```bash
cd ~/Downloads/LUNA_Mission_Control
bash diagnose_motion.sh
```
If /cmd_vel, /odom or /clock have more than one publisher, resolve duplication. Observe three true Gazebo pose samples. If they remain identical but the screen jumps, disable camera Follow/Track, deselect entities and inspect rendering/GPU; if pose changes, send output and logs. The camera may move even while physics is paused. 
Offline tests only; Gazebo, ROS, graphics and contact physics require the user's machine.
