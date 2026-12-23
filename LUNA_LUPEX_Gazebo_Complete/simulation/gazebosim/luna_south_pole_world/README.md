# LUNA BOT | Lunar South Pole Simulation — Stage 1

A self-contained Gazebo Sim environment inspired by the terrain and low-angle illumination of the Moon's south pole. **Synthetic, scaled test terrain**, not an actual Shackleton DEM. No rover, SLAM or path planner is included yet.

## Environment
- 100 m × 100 m terrain, 0.5 m mesh spacing, with matching visual and collision surfaces.
- Major crater nominal diameter 46 m, nominal bowl depth 7.1 m; nine smaller impact craters, raised rims, slopes and irregular terrain.
- 152 collidable angular rocks/boulders, assorted sizes, and fine regolith fragments (visual only). Surface friction is a provisional rigid-ground approximation; not deformable soil, wheel sinkage, or particle dust physics.
- Graded west approach for debugging and a flat rover deployment pad. Validate slopes, traction and clearance before driving. The approach is NOT a guaranteed safe route.
- Lunar gravity 1.62 m/s²; no wind, atmospheric scattering or aerodynamic dust plume simulation.
- Low-sun world with sun ~3° above horizon; shadow geometry is illustrative. Dark world has no illumination; it is intentionally black until rover lights are inserted. The main crater represents a PSR, but permanently shadowed status is not verified across lunar illumination cycles.
- `terrain_preview.png` is a hillshade visualization of the exact terrain mesh, not a Gazebo screenshot. `terrain_ground_truth.npz` and `terrain_metadata.json` are for offline validation; do not feed them to SLAM as observations.

## 1. Run directly in Gazebo Sim (Harmonic recommended)
Extract the ZIP and open a terminal in `luna_south_pole_world/`:

```bash
chmod +x run_world.sh
./run_world.sh low_sun
```

Alternative:
```bash
export GZ_SIM_RESOURCE_PATH="$PWD/models${GZ_SIM_RESOURCE_PATH:+:$GZ_SIM_RESOURCE_PATH}"
gz sim -r worlds/luna_south_pole.sdf
```

Use the dark world only after a rover with lights is added:
```bash
./run_world.sh dark
```

Headless server (requires supported EGL/graphics configuration for sensors):
```bash
./run_world.sh low_sun -s --headless-rendering
```

## 2. ROS 2 integration (Ubuntu 24.04 / Jazzy + Harmonic recommended)
Install ROS 2 Jazzy using the official installation guide first. For Jazzy, install matching ROS-Gazebo packages:
```bash
sudo apt update
sudo apt install ros-jazzy-ros-gz python3-colcon-common-extensions
source /opt/ros/jazzy/setup.bash
mkdir -p ~/luna_ws/src
```
Copy the entire extracted folder `luna_south_pole_world` to `~/luna_ws/src/`, then:
```bash
cd ~/luna_ws
colcon build --symlink-install --packages-select luna_south_pole_world
source install/setup.bash
ros2 launch luna_south_pole_world world.launch.py mode:=low_sun
```
The launch file starts Gazebo and a Gazebo→ROS `/clock` bridge. In a second terminal, source ROS and workspace setup, then `ros2 topic echo /clock --once`. Set `use_sim_time:=true` on later robot/SLAM/Nav2 nodes. For a dark test use `mode:=dark`; for server use `headless:=true`. Use `bridge_clock:=false` if another Gazebo clock bridge is already running. Do not mix incompatible ROS/Gazebo distributions. If Gazebo Classic is installed instead, this world needs migration; do not use `gazebo` to launch it.

## 3. Spawn and landmarks (Gazebo ENU-like local XY meters)
- Deployment pad: x=-38, y=-28, ground z=0.12 m. Rover spawn z depends on base-link height; place wheels above terrain (for example 0.5–0.8 m as a starting trial, not a universal value).
- West approach: x=-35, y=8, ground z≈-0.12 m.
- Mid-descent: x=-16, y=8, ground z≈-3.49 m.
- Main crater center: x=10, y=8, ground z≈-7.13 m.
- Rim reference: x=10, y=31, ground z≈1.82 m.

Coordinates are ground reference points only; not preplanned waypoint commands. No robot is spawned automatically. The terrain is finite; later navigation should treat its boundaries and uncertain returns as unsafe. Start with low velocity and inspect sensor coverage, slope, slip and stopping distance.

## 4. Next development stages
1. Create a six-wheel LUNA BOT URDF/Xacro or SDF with collision, mass, inertia, joint limits, motor/odometry plugin, IMU, 3D LiDAR, depth camera and headlamps.
2. Bridge point cloud, RGB/depth, IMU, wheel odometry, TF and `/cmd_vel` between Gazebo and ROS 2 as appropriate.
3. Configure localization and SLAM; use simulation time and test using RViz2.
4. Convert point clouds to elevation and traversability layers; explicitly detect pits/negative obstacles and unknown space.
5. Use Nav2 for planning/controller plus independent collision monitor and wheel-level failsafe. Test both sun and dark modes.

## References
- NASA, Shackleton Crater’s Illuminated Rim & Shadowed Interior: https://science.nasa.gov/resource/shackleton-craters-illuminated-rim-shadowed-interior/
- Gazebo Harmonic SDF worlds: https://gazebosim.org/docs/harmonic/sdf_worlds/
- Gazebo ROS project guide: https://gazebosim.org/docs/harmonic/ros_gz_project_template_guide/
- ROS-Gazebo clock bridge: https://github.com/gazebosim/ros_gz/blob/ros2/ros_gz_bridge/README.md

## Validation and regeneration
XML, mesh indices, asset references and crater metadata are validated offline with `scripts/validate_world.py`. Gazebo runtime was not available in the creation environment, so live physics/rendering has not been tested. Use `gz sdf -k worlds/luna_south_pole.sdf` with resource path set and run the world on your Gazebo machine.

All assets are bundled and do not require Fuel downloads. To regenerate, install numpy, scipy, Pillow and matplotlib and run `python3 scripts/generate_terrain.py`. The generated worlds/assets are already included; Python packages are not required just to run Gazebo.
