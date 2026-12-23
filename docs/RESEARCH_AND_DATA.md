# LunaBot research, data and model creation

This document records the data currently collected or generated for the
LunaBot prototype, the current AI model creation workflow, the simulation
navigation behavior, and public research references used for engineering
context.

This is an engineering reference, not a claim that the prototype is
flight-qualified or that it proves lunar water, ice or volatile resources.

## 1. Current project data inventory

| Data or artifact | Location | Current purpose | Provenance and limitation |
|---|---|---|---|
| Synthetic south-pole terrain | `simulation/gazebosim/luna_south_pole_world/` | Gazebo world, collision and visual terrain | Procedurally generated analog; not a measured lunar DEM |
| Terrain ground truth | `terrain_ground_truth.npz` | Offline elevation and validation | Synthetic grid; must not be treated as SLAM observation |
| Terrain metadata | `terrain_metadata.json` | Crater, rock and waypoint metadata | Synthetic engineering values |
| Mission terrain reference | `LUNA_Mission_Control/terrain_reference.npz` | Navigation blocking and slope reference | Offline demonstration reference; not validated SLAM |
| Rover model | `LUNA_BOT_Rover/models/luna_rover/model.sdf` | Gazebo rover, sensors, joints and bridge | Simulation prototype; not flight hardware |
| AI baseline weights | `LUNA_AI/models/weights.json` | NumPy inference for three model APIs | Deterministic synthetic baseline; not production-trained |
| AI training script | `LUNA_AI/train.py` | Recreates baseline weights | Uses generated random inputs and hand-written labels |
| Mission sample log | `LUNA_Mission_Control/samples.json` | Runtime-generated synthetic sample reports | Generated at runtime, ignored by Git; not assay data |
| Algorithm reference | `docs/ALGORITHMS.md` | Planner and state-estimation engineering context | Conceptual reference; exact mission implementations are not claimed |
| Rover subsystem reference | `docs/ROVER_SUBSYSTEMS.md` | Component roles, current implementation mapping and official images | JAXA reference renders; not LunaBot hardware or sensor data |
| Labeled subsystem dataset | `datasets/rover_subsystems/` | Proof-of-concept YOLO11 classifier training | Official JAXA reference renders; not real lunar sensor data |

The repository does not currently contain a real lunar terrain dataset, real
camera or depth labels, real rover telemetry, real GPR observations, real
sample chemistry, or trained production model weights.

## 2. AI model creation

The Gazebo simulation uses a NumPy-only model layer under
`simulation/gazebosim/LUNA_AI`. It has no TensorFlow or PyTorch runtime
dependency and can be tested without Gazebo or ROS.

### 2.1 Depth terrain hazard model

`DepthTerrainHazardModel` consumes a non-empty two-dimensional depth image.
The model:

1. Keeps finite depth values from 0.15 m to 12 m.
2. Computes eight features:
   - valid-depth fraction
   - mean depth
   - depth standard deviation
   - center-region median depth
   - median depth gradient
   - median local roughness
   - near-depth fraction below 1.5 m
   - invalid-depth fraction
3. Normalizes the features using stored mean and scale values.
4. Runs a small multilayer perceptron.
5. Returns a hazard score, `CLEAR` / `CAUTION` / `HAZARD` label, and
   safe-to-drive advisory.

The mission supervisor converts Gazebo depth encodings (`32FC1`, `16UC1`,
and `8UC1`) to meters before inference. The depth report is displayed in the
dashboard, but it does not override existing LiDAR or reference-terrain safety.

### 2.2 Mission site-ranking model

`MissionSiteRanker` accepts eight normalized values in this order:

1. science value
2. distance cost
3. terrain risk
4. slope risk
5. thermal margin
6. battery reserve
7. communications margin
8. uncertainty

The model returns a score and `PREFERRED` / `REVIEW` recommendation. It is
currently an API for future mission-control integration; it is not yet used
to select a sample region.

### 2.3 Subsystem health model

`SystemHealthModel` accepts six normalized values in this order:

1. battery margin
2. thermal margin
3. communication margin
4. localization quality
5. sensor freshness
6. tilt or attitude risk

The model returns a health score and `SAFE` / `REVIEW` status. It is currently
an API only and is not connected to real power, thermal or communications
hardware.

### 2.4 Baseline training method

`LUNA_AI/train.py` creates deterministic synthetic training examples:

- 1,800 random examples for each model.
- Hand-written label rules that express the intended behavior.
- A NumPy multilayer perceptron with one hidden layer.
- 4,500 gradient-descent iterations per model.
- A fixed random seed for repeatable baseline weights.

The script writes `LUNA_AI/models/weights.json`. The baseline is useful for
API and integration testing, but it is not a validated model. It cannot
measure real lunar terrain, water, ice or subsystem reliability.

### 2.5 YOLO11 production workflow

YOLO11 remains a reference for a future production terrain-perception model.
The repository does not include a YOLO training package, complete dataset or
trained `best.onnx` file.

A production workflow should:

1. Prepare a YOLO segmentation dataset.
2. Fine-tune `yolo11n-seg` for terrain classes.
3. Validate on independent terrain sequences.
4. Export `best.pt`, `best.onnx` or TensorRT `best.engine`.
5. Publish only advisory terrain detections to a safety layer.

The intended classes are:

- `boulder`
- `crater_rim`
- `steep_slope`
- `safe_soil`
- `fiducial`

These classes describe terrain hazards. They do not detect water or volatiles.

## 3. Simulation terrain and rover data

### 3.1 Terrain

The complete simulation is under `simulation/gazebosim`.

- The terrain extent is 100 m × 100 m.
- The reference grid spacing is 0.5 m.
- The terrain is generated by `luna_south_pole_world/scripts/generate_terrain.py`.
- The world includes low-sun and dark variants.
- The generated terrain is a synthetic analog, not a measured Shackleton DEM.
- The terrain is not a validated lunar physics or illumination model.

The terrain generator creates:

- A visual mesh and matching collision mesh.
- A procedural regolith texture.
- Synthetic crater geometry.
- Synthetic rock models.
- Offline ground-truth arrays and metadata.

### 3.2 Rover

The rover model at `LUNA_BOT_Rover/models/luna_rover/model.sdf` contains:

- Dynamic rover body and wheel assemblies.
- Four independent suspension joints.
- Drill feed and spin joints.
- Depth camera, LiDAR, IMU and odometry.
- Solar-panel, radiator and payload visuals.
- ROS-Gazebo topic mappings in `bridge.yaml`.

The model is for software integration and demonstration. It does not validate
wheel traction, regolith interaction, dust, vacuum, radiation, thermal cycling
or flight structural behavior.

### 3.3 Runtime mission data

The mission supervisor reads the fixed terrain reference and live sensor
streams:

- `/odom`
- `/scan`
- `/imu`
- `/joint_states`
- `/clock`
- `/terrain/depth`

It publishes:

- `/cmd_vel`
- `/luna/drill/feed_cmd`
- `/luna/drill/spin_cmd`
- `/luna/ui/state`
- `/luna/ui/map`

The sample report is synthetic. It includes a synthetic mass, ice-weight
fraction, temperature, feed stroke and duration, but these values are not
physical assay measurements.

## 4. Navigation and safety behavior

### 4.1 Grid and route planning

`LUNA_Mission_Control/navigation.py` defines a 201 × 201 grid:

- 0.5 m resolution
- origin at `(-50, -50)`
- 100 m × 100 m operating area

The current implementation uses:

- A*-style best-first search for the normal route.
- Dijkstra-style one-search selection for the nearest unsampled region.
- Monotonic waypoint progression.
- Obstacle-checked lookahead.
- Turn hysteresis and speed-rate limiting.
- A 16-degree slope limit in the offline reference.
- Inflated static and live obstacle clearance.

The project uses the algorithms as engineering references, but the current
simulation implementation is not a full Nav2 or SLAM system.

### 4.2 Live terrain fusion

The mission supervisor:

- Converts LiDAR endpoints to grid cells.
- Marks free and hit cells from scan rays.
- Inflates persistent hits.
- Ignores only known traversable small-rock endpoints in the synthetic
  reference.
- Replans only after persistent evidence and a minimum replan interval.

This behavior is demonstration logic. It is not a validated localization,
mapping or negative-obstacle detection system.

### 4.3 Safety and stop behavior

The supervisor:

- Stops commands when `/clock` stops advancing.
- Holds routes and drill commands during a pause.
- Detects duplicate `/cmd_vel`, `/odom` and `/clock` publishers.
- Prevents driving while the drill is extended.
- Requires stationary and level settling before drilling.
- Aborts or retracts the drill when a control or feedback timeout occurs.

These checks are software demonstration safeguards. They are not a substitute
for an independent safety controller or hardware emergency-stop system.

### 4.4 Offline tests

The current mission-control tests cover:

- Route generation and known terrain cells.
- Inflation and blocked-cell behavior.
- Motion-rate limits and turn behavior.
- Region selection and safe sample candidates.
- Supervisor state transitions.
- Pause and clock-stall behavior.

The tests do not validate live Gazebo physics, contact behavior, wheel
traction, graphics, GPU behavior or lunar environmental physics.

## 5. Data collection and model-development plan

### 5.1 Terrain and camera data

Collect:

- RGB images with synchronized depth images.
- Camera intrinsics and extrinsics.
- Rover pose and wheel odometry.
- LiDAR scans and point clouds.
- Ground-truth slope, roughness and obstacle labels.
- Terrain type, rock size and crater-rim annotations.
- Train, validation and test splits by separate terrain sequences.

Do not randomly split adjacent frames from the same traverse. That can leak
near-identical scenes into training and test sets.

### 5.2 Sampling and science data

Collect:

- Site coordinates and region identifiers.
- Terrain and illumination context.
- GPR or subsurface observations, when available.
- Drill depth and feed-force telemetry.
- Sample depth and handling metadata.
- Instrument calibration and blank measurements.
- Repeat measurements and uncertainty.
- Confirmed sample chemistry from a calibrated instrument.

Do not label a site as water-bearing from a depth image or a synthetic score.

### 5.3 Power, thermal and communications data

Collect:

- Battery voltage, current, state of charge and reserve.
- Solar-array output and illumination.
- Battery and electronics temperatures.
- Heater and radiator state.
- Link quality, latency and communications coverage.
- Localization covariance and sensor freshness.
- Rover tilt, slip and wheel-current telemetry.

These values should be normalized only after the real sensor ranges and
calibration are known.

### 5.4 Proposed model workflow

1. Freeze the sensor interfaces and units.
2. Create a labeled dataset with explicit provenance.
3. Split data by independent missions or terrain sequences.
4. Train a baseline and record hyperparameters.
5. Evaluate with held-out terrain and hardware sessions.
6. Compare against deterministic rules and human-reviewed labels.
7. Measure calibration, false-positive and false-negative rates.
8. Test degraded sensors and communications loss.
9. Promote a model only after a safety review.

## 6. Research and reference links

The links below provide public engineering context. They are not evidence
that LunaBot uses the exact hardware, software or internal algorithms of the
referenced missions.

### Lunar mission and rover context

- [JAXA Lunar Polar Exploration (LUPEX)](https://humans-in-space.jaxa.jp/en/biz-lab/tech/lupex/)
- [JAXA LUPEX program overview](https://www.exploration.jaxa.jp/e/program/lunarpolar/)
- [NASA lunar south-pole and Shackleton crater resource](https://science.nasa.gov/resource/shackleton-craters-illuminated-rim-shadowed-interior/)
- [NASA rover-mounted GPR analog study](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/20090012408.pdf)

The JAXA page identifies a 1.5 m earth auger, navigation and hazard cameras,
lights, IMU, star tracker, power, communications and thermal subsystems.
Those components are useful system-reference context, not a LunaBot hardware
design.

### AI, perception and datasets

- [Ultralytics YOLO11 documentation](https://docs.ultralytics.com/models/yolo11/)
- [Ultralytics repository](https://github.com/ultralytics/ultralytics)
- [Ultralytics segmentation task](https://docs.ultralytics.com/tasks/segment/)
- [Ultralytics training documentation](https://docs.ultralytics.com/modes/train/)
- [YOLO11n-seg pretrained weights](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n-seg.pt)
- [YOLO11 arXiv paper](https://arxiv.org/abs/2410.17725)
- [Artificial Lunar Landscape Dataset](https://www.kaggle.com/datasets/romainpessia/artificial-lunar-rocky-landscape-dataset)
- [NASA Open Data](https://data.nasa.gov/)
- [NASA Lunar Data Catalog](https://www.lroc.asu.edu/data/)

The Kaggle dataset is useful for an initial lunar-like segmentation baseline.
It is not a substitute for synchronized real-camera, depth and rover-pose
data from a controlled testbed.

### ROS 2 and simulation

- [ROS 2 Humble documentation](https://docs.ros.org/en/humble/)
- [Gazebo Harmonic documentation](https://gazebosim.org/docs/harmonic/)
- [Gazebo Harmonic SDF world guide](https://gazebosim.org/docs/harmonic/sdf_worlds/)
- [Gazebo ROS project guide](https://gazebosim.org/docs/harmonic/ros_gz_project_template_guide/)
- [ROS-Gazebo bridge repository](https://github.com/gazebosim/ros_gz)
- [Nav2 documentation](https://docs.nav2.org/)
- [robot_localization package](https://github.com/cra-ros-pkg/robot_localization)
- [YOLO ROS 2 bridge](https://github.com/AI4ROS/yolo_ros)
- [RTAB-Map ROS 2 SLAM](https://github.com/introlab/rtabmap_ros)
- [Elevation Mapping CuPy](https://github.com/leggedrobotics/elevation_mapping_cupy)
- [BehaviorTree.CPP](https://github.com/BehaviorTree/BehaviorTree.CPP)
- [py_trees_ros](https://github.com/splintered-reality/py_trees_ros)
- [NVIDIA Isaac Lab](https://github.com/isaac-sim/IsaacLab)

### Path planning and state estimation

- [A* paper: Hart, Nilsson and Raphael, 1968](https://doi.org/10.1109/TSSC.1968.300136)
- [Dijkstra's shortest-path paper, 1959](https://doi.org/10.1007/BF01386390)
- [D* Lite: Koenig and Likhachev, 2002](https://www.aaai.org/Papers/AAAI/2002/AAAI02-0625.pdf)
- [RRT* paper: Karaman and Frazzoli, 2011](https://doi.org/10.1177/0278364911406761)
- [Kalman filter original paper](https://doi.org/10.1115/1.3662552)

The current simulation uses a compact grid planner and local route tracker.
It is not a direct implementation of the cited papers or a complete Nav2,
SLAM or state-estimation stack.

## 7. Current status and next evidence required

The repository currently demonstrates:

- A complete local Gazebo and dashboard launch.
- Rover motion, sensor, drill and suspension interfaces.
- Manual, waypoint and sampling workflows.
- Offline terrain and route planning.
- Advisory depth-camera AI reporting.

The repository does not yet demonstrate:

- A real lunar dataset or trained production model.
- A validated GPR processing pipeline.
- A real volatile-analysis instrument.
- A calibrated sample or water measurement.
- Real power, thermal or communications hardware.
- Validated wheel traction or regolith physics.
- End-to-end hardware autonomy.

The next evidence should come from controlled camera/depth labels,
independent terrain sequences, real rover telemetry, calibrated instrument
measurements and live Gazebo/ROS testing on a compatible Linux machine.
