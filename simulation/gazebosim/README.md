# LUNA Gazebo simulation

ROS 2 / Gazebo Sim lunar rover demonstration: synthetic south-pole terrain, V2 rover, region-based sampling, and the latest stability update. Includes ROS-Gazebo parameter bridge configuration and ROSBridge WebSocket dashboard (local ports 9090 and 8080).

## Layout
- `luna_south_pole_world/`: SDF worlds, terrain generator, ROS 2 launch file, package metadata and assets.
- `LUNA_BOT_Rover/`: SDF/URDF, meshes, Gazebo launch script and `bridge.yaml`.
- `LUNA_Mission_Control/`: mission controller, navigation, browser dashboard, offline tests and isolated launch.
- `LUNA_AI/`: NumPy-only terrain, site-ranking and subsystem-health model APIs, synthetic baseline weights and tests.

## Run
Use the existing ROS 2 Humble installation with compatible Gazebo Harmonic / ros_gz packages, robot_state_publisher, rosbridge_suite, and Python NumPy. The terrain generator also requires SciPy, Pillow and Matplotlib. The older world-only README describes a separate Jazzy option; the full stack scripts target Humble.

From this directory:

```bash
bash run.sh low_sun
# or bash run.sh dark
```

Open http://127.0.0.1:8080 in a browser on the simulation computer. Stop earlier Gazebo/bridge/dashboard sessions first. Ctrl+C stops the isolated session. The original large terrain visual mesh, collision mesh and texture are included; the startup script regenerates them from the seeded generator if missing. Use `python3 luna_south_pole_world/scripts/generate_terrain.py` to generate them independently before world-only launch.

The mission supervisor subscribes to `/terrain/depth` and publishes an
advisory depth-camera terrain report to the dashboard. The report does not
override existing LiDAR/reference terrain safety logic. See `LUNA_AI/README.md`
for model scope and synthetic-baseline limitations.

The terrain is a synthetic analog, not a measured lunar elevation dataset. The mission uses an offline terrain reference, not a validated SLAM system. Live Gazebo/ROS tests and lunar physics have not been validated by this repository packaging.
