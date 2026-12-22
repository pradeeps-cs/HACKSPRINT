# LunaNav-X ROS 2 Workspace

This workspace contains the executable software engineering model for the
LUPEX-style lunar polar prospecting rover.

## Packages

### `lunavx_msgs`

Typed ROS 2 interfaces shared across the rover:

- `TerrainHazard`
- `RoverHealth`
- `ProspectingEvidence`
- `SafetyDecision`

### `lunavx_ai`

Custom YOLO11 segmentation perception:

- Fine-tunes a lunar terrain model.
- Exports `.onnx` and TensorRT `.engine` models.
- Publishes `TerrainHazard`.

### `lunavx_safety`

Hard-limit safety supervisor:

- Subscribes to terrain perception and rover health.
- Publishes `SafetyDecision`.
- Enforces slope, obstacle, localization, battery, thermal, and
  communications limits.

### `lunavx_planning`

Terrain-aware global planning and replanning:

- Dijkstra baseline
- A* primary route
- D* Lite incremental replanning

## Build

```bash
cd ros2_ws
colcon build --symlink-install
source install/setup.bash
```

Build only the current packages:

```bash
colcon build --symlink-install \
  --packages-select lunavx_msgs lunavx_ai lunavx_safety lunavx_planning
```

## Run perception

```bash
ros2 launch lunavx_ai lunavx_vision.launch.py
```

## Run safety supervisor

```bash
ros2 launch lunavx_safety lunavx_safety.launch.py
```

## Run planner

```bash
ros2 launch lunavx_planning lunavx_planning.launch.py
```

## Expected topics

```text
/camera/image_raw           sensor_msgs/Image
/lunavx/terrain_hazards     lunavx_msgs/TerrainHazard
/lunavx/rover_health        lunavx_msgs/RoverHealth
/lunavx/safety_decision     lunavx_msgs/SafetyDecision
/lunavx/global_plan         nav_msgs/Path
```

The safety supervisor is the final gate for rover motion. The AI perception
model is advisory and does not directly command actuators.
