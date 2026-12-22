# LunaNav-X Algorithm Engineering Reference

This file explains the navigation and state-estimation algorithms used by the
LunaNav-X engineering model. The attached reference tables identify these as
algorithms used in lunar/planetary rover engineering contexts. This project
does not claim to reproduce the exact internal implementations used by
ISRO or NASA.

For the current collected-data inventory, AI model creation workflow,
simulation inputs and public research links, see
[Research, data and model creation](RESEARCH_AND_DATA.md).

The project uses the algorithms as a mission-reference set, then selects a
specific algorithm for each rover task.

---

## 1. Global path planning

Global path planning finds a route through a terrain map before motion begins.
For LunaNav-X, the terrain map contains:

- Slope
- Rock and crater hazards
- Illumination
- Thermal state
- Battery and return-energy cost
- Communications coverage
- Localization confidence

The planner produces a sequence of waypoints. A safety supervisor can reject
any route that violates a hard limit.

### Dijkstra

**Use in LunaNav-X:** Deterministic baseline and validation.

Dijkstra searches every reachable node in increasing cost order. It finds the
lowest-cost route when every edge cost is non-negative.

**Why it is used**

- Simple and deterministic.
- Useful as a trusted baseline for comparing other planners.
- Makes it easy to verify route-cost calculations.

**How it works**

1. Start at the rover position.
2. Assign the start node a cost of zero.
3. Expand the lowest-cost unvisited node.
4. Update neighboring nodes when a cheaper route is found.
5. Stop when the goal node has the lowest known cost.

**Project role:** Compare the AI-assisted route with a lowest-cost route and
test whether the constraints engine is functioning correctly.

### A*

**Use in LunaNav-X:** Primary nominal global route planner.

A* is Dijkstra with a heuristic that estimates the remaining distance to the
goal. It normally reaches the goal faster while preserving optimality when the
heuristic is admissible.

**Why it is used**

- Goal-oriented and faster than Dijkstra for a large terrain grid.
- Well suited to the rover's bounded South Pole operating area.
- Can use the same cost map as Dijkstra.

**How it works**

1. For each node, calculate `f(n) = g(n) + h(n)`.
2. `g(n)` is the cost from the rover to node `n`.
3. `h(n)` is an estimated cost from node `n` to the goal.
4. Expand the node with the lowest `f(n)`.
5. Continue until the goal is reached.

**Project role:** Generate the normal route from the rover to a candidate
survey location.

### D* Lite

**Use in LunaNav-X:** Replanning after terrain or hazard changes.

D* Lite updates an existing route when the map changes, instead of rebuilding
the complete route from scratch.

**Why it is used**

- Supports replanning when a new boulder, crater, slope, or communications
  issue is discovered.
- Avoids unnecessary recomputation.
- Suitable for a rover that receives new camera, depth, and LiDAR observations
  while moving.

**How it works**

1. Compute an initial route.
2. Monitor the terrain and cost map.
3. When an edge cost changes, update affected nodes.
4. Recompute only the affected route portion.
5. Send the updated route to the motion controller.

**Project role:** Replan when the YOLO perception model or local mapping
system detects a new hazard.

### RRT*

**Use in LunaNav-X:** Optional complex-motion planner.

RRT* builds a sampled motion tree and improves the route over time. It is
useful when the rover's motion constraints, obstacles, or terrain geometry
make a grid planner insufficient.

**Why it is used**

- Supports nonholonomic and complex motion planning.
- Useful for tight obstacle fields or a rover with turning constraints.
- Can produce a smoother, lower-cost route through repeated improvement.

**How it works**

1. Randomly sample a reachable rover state.
2. Connect it to the nearest existing state.
3. Check the new path for collisions and terrain limits.
4. Rewire nearby states to lower the total cost.
5. Continue sampling until the route is acceptable.

**Project role:** A secondary planner for complex motion tests. A* remains
the primary nominal planner because it is easier to explain and validate.

### Planned planner selection

| Situation | Algorithm |
|---|---|
| Baseline route and test comparison | Dijkstra |
| Normal route to a survey point | A* |
| New hazard or changed terrain | D* Lite |
| Complex nonholonomic motion | RRT* |

---

## 2. Rover state estimation

State estimation combines sensor measurements to estimate the rover's:

- Position
- Velocity
- Orientation
- Angular velocity
- Sensor or localization uncertainty

The estimate must remain available when one sensor becomes unreliable.

### Kalman Filter

**Use in LunaNav-X:** Conceptual baseline for linear state estimation.

The Kalman Filter predicts the next state and then corrects it using
measurements. It combines a prediction and a measurement according to their
uncertainties.

**Why it is used**

- Provides a clear model for prediction and correction.
- Helps explain how measurement noise is reduced.
- Forms the basis of the Extended Kalman Filter.

**Project role:** A teaching and validation baseline. The rover uses the
Extended Kalman Filter for its nonlinear model.

### Extended Kalman Filter

**Use in LunaNav-X:** Primary general rover state estimator.

The Extended Kalman Filter linearizes nonlinear rover motion and sensor
models around the current estimate.

**Why it is used**

- Suitable for rover motion, orientation, wheel odometry, and IMU fusion.
- Produces position, velocity, orientation, covariance, and uncertainty.
- Supported by ROS 2 `robot_localization` EKF implementations.

**How it works**

1. Predict the rover state from the motion model.
2. Predict the state covariance.
3. Compare a sensor measurement with the predicted measurement.
4. Calculate the Kalman gain from measurement and prediction uncertainty.
5. Correct the state and covariance.

**Project role:** Fuse wheel odometry and IMU data for the main rover state
estimate.

### Complementary Filter

**Use in LunaNav-X:** Fast orientation estimation and a simple fallback.

A complementary filter combines a fast sensor with a stable sensor:

- Gyroscope: fast short-term orientation.
- Accelerometer or magnetometer: long-term orientation reference.

**Why it is used**

- Low computation cost.
- Useful for an embedded controller or a simple orientation fallback.
- Easy to tune and test.

**How it works**

1. Integrate gyroscope data for short-term orientation.
2. Estimate orientation from accelerometer or magnetometer data.
3. Blend the two estimates with configurable weights.
4. Limit the result to a valid orientation range.

**Project role:** A lightweight attitude filter for embedded or degraded-mode
testing. The EKF remains the primary rover state estimator.

### LiDAR-Inertial Odometry

**Use in LunaNav-X:** Optional LiDAR-inertial localization.

LIO combines LiDAR scan geometry with IMU motion estimates.

**Why it is used**

- Works in environments with low visual texture.
- Supports 3D terrain and obstacle mapping.
- The IMU reduces scan-motion distortion.

**How it works**

1. Correct the LiDAR scan using IMU motion.
2. Match the corrected scan against a local map or previous scan.
3. Estimate the motion between scans.
4. Fuse the motion estimate with the IMU in a state estimator.

**Project role:** A candidate localization mode when a 3D LiDAR is available.

### Visual-Inertial Odometry

**Use in LunaNav-X:** Optional camera-inertial localization.

VIO combines camera feature tracking with IMU measurements.

**Why it is used**

- Uses a camera that is already required for terrain perception.
- Supports localization in visually distinct terrain.
- Can provide local pose estimates when wheel odometry drifts.

**How it works**

1. Detect and track visual features.
2. Estimate camera motion from feature changes.
3. Predict motion using the IMU.
4. Optimize or fuse the visual and inertial estimates.

**Project role:** A candidate localization mode for stereo or monocular camera
systems. It is not a substitute for the safety supervisor.

### Planned estimator selection

| Situation | Algorithm |
|---|---|
| Main rover state estimate | Extended Kalman Filter |
| Embedded attitude fallback | Complementary Filter |
| 3D LiDAR available | LiDAR-Inertial Odometry |
| Camera and IMU available | Visual-Inertial Odometry |
| Linear baseline and algorithm test | Kalman Filter |

---

## 3. Project integration rules

The algorithms are not used as independent "AI decisions." They are
connected through explicit interfaces:

```text
Camera / LiDAR / IMU / wheel encoders
  -> State estimator
  -> Rover pose and covariance
  -> Terrain and hazard map
  -> Global planner
  -> Safe route
  -> Safety supervisor
  -> Motion command
```

### Required safety checks

Every planned route or state estimate must pass:

- Maximum slope
- Minimum obstacle clearance
- Localization covariance threshold
- Battery reserve
- Thermal limit
- Communications policy
- Return-to-lander feasibility

If a safety check fails:

1. Stop or hold the rover.
2. Preserve the latest telemetry and map.
3. Request replanning with D* Lite.
4. Request operator review if the route remains outside the approved limits.

---

## 4. Validation plan

### Global planner tests

- Compare A* and Dijkstra on the same terrain grid.
- Verify that A* returns the same optimal cost when the heuristic is
  admissible.
- Inject a new hazard and verify D* Lite replanning.
- Test RRT* only on constrained motion cases.

### State-estimator tests

- Inject Gaussian sensor noise.
- Test wheel-slip and odometry drift.
- Test IMU bias and camera/LiDAR dropout.
- Verify covariance growth and safe-stop behavior.
- Compare EKF estimates against a known simulated ground truth.

### Acceptance metrics

- Route success rate
- Collision-free travel
- Localization error
- Replanning latency
- Battery and thermal reserve
- Safe-stop response time
- Sensor-dropout recovery

---

## 5. Honest scope

The attached algorithm tables are engineering references. They do not prove
that a particular ISRO or NASA mission uses the exact same implementation,
tuning, hardware, or software package.

The engineering selection for the first LunaNav-X build is:

- A* for the primary route
- D* Lite for local replanning
- Dijkstra for baseline validation
- EKF for the primary rover state estimate
- Complementary filtering as a lightweight fallback

LIO and VIO remain optional sensor-specific modes until the target rover
hardware and sensor models are selected.
