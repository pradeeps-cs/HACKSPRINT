# LunaBot

LunaBot is a software prototype for a lunar polar prospecting rover. It
combines a Gazebo simulation, ROS 2 packages, terrain perception, navigation,
mission control, and explainable sampling workflows.

> This repository is a research and engineering prototype. It is not
> flight-qualified hardware and does not prove water or volatile detection.

## Repository layout

```text
simulation/
  gazebosim/
    LUNA_BOT_Rover/       Rover SDF/URDF, sensors and ROS-Gazebo bridge
    LUNA_Mission_Control/ Mission supervisor, navigation and dashboard
    LUNA_AI/              NumPy AI model APIs and synthetic baseline weights
    luna_south_pole_world/ Synthetic terrain package and Gazebo worlds
    run.sh                Start the complete isolated simulation

ros2_ws/
  src/
    lunavx_msgs/          ROS 2 interfaces
    lunavx_ai/            YOLO terrain-perception package
    lunavx_safety/        Safety supervisor
    lunavx_planning/      Planning algorithms and ROS 2 planner node
    lunavx_mission/       Mission-state-machine draft

docs/
  ALGORITHMS.md
```

The `ros2_ws` packages are source packages. The Gazebo stack is the complete
local demonstration and is the recommended starting point for rover-building
work.

## Start the Gazebo simulation

The full stack targets Ubuntu with ROS 2 Humble, Gazebo Harmonic,
`ros_gz`, `rosbridge_suite`, NumPy and standard ROS 2 message packages.

```bash
cd simulation/gazebosim
bash run.sh low_sun
```

Use `bash run.sh dark` for the dark-world variant. Open
`http://127.0.0.1:8080` on the simulation computer.

The run script starts one isolated Gazebo partition, ROS domain, bridge,
mission supervisor and dashboard. Press `Ctrl+C` in the launch terminal to
stop the complete session.

## AI model layer

The `LUNA_AI` package provides ROS-independent NumPy inference:

- `DepthTerrainHazardModel`: advisory terrain classification from depth
  images.
- `MissionSiteRanker`: ranking API for candidate regolith sampling sites.
- `SystemHealthModel`: operational-health API for power, thermal,
  communications and navigation margins.

Run its tests:

```bash
cd simulation/gazebosim/LUNA_AI
python3 test_models.py
```

The included weights are deterministic synthetic baselines. They are not
trained from real lunar measurements and must not be interpreted as evidence
of water or ice.

## Build the ROS 2 workspace

```bash
cd ros2_ws
colcon build --symlink-install \
  --packages-select lunavx_msgs lunavx_ai lunavx_safety lunavx_planning
source install/setup.bash
```

The YOLO package requires Ultralytics and a compatible model weight file.
The repository does not contain a trained `best.onnx` file.

## What is implemented

- Synthetic 100 m × 100 m lunar-polar terrain.
- Rover SDF/URDF with wheels, suspension, drill, depth camera, LiDAR, IMU,
  odometry and ROS-Gazebo bridge configuration.
- Manual, waypoint-navigation and region-sampling mission modes.
- LiDAR/reference-terrain navigation and persistent-obstacle checks.
- Advisory depth-camera AI terrain reporting.
- Synthetic drill, sample-report and suspension-feedback demonstration.
- ROS 2 message, safety, planning and perception source packages.

## What is not implemented

- A real GPR sensor or subsurface-processing pipeline.
- A physical drill, sample handling or volatile-analysis instrument.
- Real power, thermal or communications hardware interfaces.
- A real lunar terrain dataset or trained production AI weights.
- Flight-qualified safety, thermal, radiation, dust or vacuum behavior.
- Full end-to-end hardware integration.

## Validation status

The repository includes offline Python, navigation and syntax tests. Live
Gazebo, ROS, graphics, contact-physics, wheel traction and lunar-environment
behavior require testing on a compatible Linux machine.

The synthetic terrain, sample values and AI weights are demonstration data.
Use them for software integration and UI testing only.

## Project guidance

- Keep safety and motion decisions in the mission supervisor or an
  independent safety layer.
- Treat AI outputs as advisory until validated on real labeled data.
- Keep generated assets, caches, logs and sample data out of Git.
- Use the Gazebo simulation as the integration target before hardware work.
- Do not expose the local ROS bridge or dashboard to an untrusted network.
