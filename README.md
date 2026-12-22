# LunaBot

**LunaBot is a startup concept for a lightweight lunar polar prospecting
rover that combines subsurface radar scouting, targeted regolith sampling,
and explainable mission-planning software.**

The intended users are lunar mission planners, space agencies, research
institutes, instrument teams, and lunar lander or rover companies.

> LunaBot is a concept and software prototype. It is not flight-qualified
> hardware, and it does not currently prove water detection or lunar
> resource recovery.

---

## 1. Problem statement

Lunar missions need ground measurements to understand:

- Where possible water and volatile resources may occur.
- How candidate sites are distributed across a region.
- Which locations merit further investigation.
- How much confidence is supported by the available evidence.

Delivering and operating complex prospecting missions is expensive. A
lighter rover could make a focused survey campaign more practical, but it
must still operate under severe lunar polar constraints.

LunaBot proposes a 50–100 Earth-day survey campaign. The goal is to help
mission teams prioritize locations for future exploration by combining
subsurface radar observations, terrain context, and targeted sample
measurements.

---

## 2. LunaBot solution

LunaBot proposes a rover system with three linked parts:

1. **Subsurface radar scouting**
   - Use rover-mounted ground-penetrating radar (GPR) to map subsurface
     structure and identify anomalies.
   - GPR is an indicator of structure, not proof of water.

2. **Targeted regolith sampling**
   - Use a drill or auger at selected locations.
   - Collect samples from a depth that is supported by the final rover mass,
     power, thermal, and mechanical budgets.

3. **Mission planning and evidence mapping**
   - Combine radar, terrain, illumination, temperature, power,
     communications, and sample data.
   - Rank candidate locations by science value and operational risk.
   - Show the reason, confidence, and uncertainty behind every
     recommendation.

The proposed result is a georeferenced evidence map for mission planners,
not a claim that a particular location contains mineable water.

---

## 3. Mission concept and operating workflow

The proposed LunaBot workflow is:

1. **Survey the terrain**
   - Move through a permitted lunar polar region.
   - Build a local terrain and hazard map.
   - Use GPR to observe subsurface structure.

2. **Combine observations**
   - Combine GPR data with terrain slope, illumination, temperature,
     battery state, communications coverage, localization quality, and
     other sensor observations.
   - Preserve uncertainty and sensor provenance.

3. **Rank candidate sampling locations**
   - Estimate expected science value.
   - Account for travel cost, terrain risk, thermal risk, energy reserve,
     communications availability, and return feasibility.
   - Explain why a location is recommended or rejected.

4. **Collect a regolith sample**
   - Stop at a selected location.
   - Deploy a drill or auger.
   - Record sample depth, location, time, and instrument status.

5. **Analyze the sample**
   - Use a modular instrument package to assess water and other volatile
     content.
   - Keep the instrument package separate from the rover's navigation and
     safety system.

6. **Update the evidence map**
   - Combine radar, surface, and sample evidence.
   - Mark observed, inferred, and unknown areas.
   - Recommend repeat measurements or follow-up locations where evidence
     is weak or conflicting.

---

## 4. Preliminary design targets

The values below are **preliminary targets for engineering discussion**.
They are not validated specifications.

| Area | Preliminary target |
|---|---|
| Mission duration | 50 Earth days baseline; 100 Earth days stretch |
| Rover mass | Lightweight target; final mass is TBD |
| Sampling depth | Up to 1.5 m only if mass, power, thermal, and mechanical budgets support it; otherwise TBD |
| Operating region | Lunar polar terrain, initially prioritizing illuminated or intermittently shadowed areas |
| Autonomy | Supervised autonomy with operator-defined limits, route review, and safe-stop behavior |

### Mission duration

The 50–100-day figure is elapsed mission time, not continuous driving.
Lunar darkness, temperature, battery state, communications, and rover
survival constraints may limit when the rover can operate.

The 50–100-day goal requires detailed energy, thermal, dust,
communications, and survival analysis.

### Rover mass

The final rover mass is not known. Adding GPR, a drill or auger, sample
handling, a modular analyzer, batteries, thermal control, and
communications hardware requires a mass and power trade study.

No closed mass budget is claimed.

### Sampling depth

A depth of up to 1.5 m is a target only if the final rover architecture can
support it. The final depth remains TBD until mechanical, power, thermal,
and mass budgets are evaluated.

### Operating region

LunaBot initially targets illuminated or intermittently shadowed lunar
polar terrain. The project does not claim that it can safely operate deep
inside permanently shadowed regions.

### Autonomy

LunaBot proposes supervised autonomy:

- Operator-defined safety limits.
- Route and observation review.
- Explicit safe-stop behavior.
- Operator review outside the approved operating envelope.

---

## 5. Proposed innovation

GPR and sampling are not unique by themselves. Similar measurement
approaches are used in lunar exploration research.

LunaBot's proposed innovation is an explainable planning system that
combines:

- Expected science value.
- Thermal margin.
- Energy reserve.
- Terrain risk.
- Communications availability.
- Return feasibility.
- Evidence confidence and uncertainty.

The system would explain why a location is selected, rejected, or
recommended for a repeat observation.

This is a hypothesis to validate. It is not a proven competitive advantage
or a demonstrated flight capability.

---

## 6. Startup and customer hypothesis

The likely first LunaBot product is **mission-planning and evidence-mapping
software**.

A later step could be a rover or hosted-payload demonstration if customer
demand and a flight partner are secured.

Potential customers include:

- Space agencies.
- Research institutes.
- Instrument teams.
- Lunar mission providers.
- Lunar lander or rover companies.

No buyers, revenue, commercial lunar-water market, or customer validation
is claimed.

---

## 7. Current project status

The repository is a software engineering prototype for a future LunaBot
rover. It is not a complete rover, GPR system, drill, sample-handling
system, analyzer, or flight mission.

### Implemented repository software

The `ros2_ws` workspace contains:

- `lunavx_msgs`
  - Typed ROS 2 interfaces for terrain hazards, rover health,
    prospecting evidence, safety decisions, and mission commands/state.
- `lunavx_ai`
  - YOLO11 segmentation training and export commands.
  - A ROS 2 camera node that publishes `TerrainHazard`.
  - Configuration for a lunar terrain dataset and vision node.
- `lunavx_safety`
  - A ROS 2 safety supervisor.
  - Checks terrain, slope, obstacle clearance, localization covariance,
    battery reserve, temperatures, and optional communications policy.
- `lunavx_planning`
  - Dijkstra, A*, and D* Lite algorithm implementations.
  - A ROS 2 planner node that consumes an occupancy grid and safety
    decision and publishes a `nav_msgs/Path`.
- `lunavx_mission`
  - A pure Python mission-state-machine draft.
  - It is not yet connected to a ROS 2 mission node or launch file.

### Not implemented in this repository

The repository does not currently contain:

- A GPR sensor model or GPR processing pipeline.
- A drill or auger controller.
- Sample handling or preservation logic.
- A sample chemistry or volatile-analysis instrument.
- A trained YOLO model weight file or complete training dataset.
- A complete rover hardware interface.
- Flight-qualified thermal, radiation, dust, or vacuum control.
- A complete end-to-end mission integration.

The current software is a foundation for future engineering work. It does
not validate LunaBot's proposed science workflow.

---

## 8. Repository structure

```text
README.md
LunaBot_AI_Model_Links.md
docs/
  ALGORITHMS.md
ros2_ws/
  README.md
  src/
    lunavx_msgs/
    lunavx_ai/
    lunavx_safety/
    lunavx_planning/
    lunavx_mission/
```

The main source packages are under:

```text
ros2_ws/src/
```

The repository also contains algorithm and model-reference documents.
These documents explain the engineering approach but do not turn the
prototype into flight hardware.

---

## 9. How to run the existing software

The repository currently provides ROS 2 source packages, not a complete
prebuilt mission system.

### Requirements

- A ROS 2 environment with `colcon`.
- Python 3.
- Required ROS 2 message and sensor packages.
- Ultralytics for the AI training and inference package.
- A compatible model file for the AI node.

The repository does not include a trained `best.onnx` weight file.

### Build the available packages

From the repository root:

```bash
cd ros2_ws
colcon build --symlink-install \
  --packages-select lunavx_msgs lunavx_ai lunavx_safety lunavx_planning
source install/setup.bash
```

Install Ultralytics when using the AI package:

```bash
pip install ultralytics
```

### Run the AI perception node

The node expects a camera image on:

```text
/camera/image_raw
```

It publishes:

```text
/lunavx/terrain_hazards
```

Start it with:

```bash
ros2 launch lunavx_ai lunavx_vision.launch.py
```

The default configuration points to `best.onnx`. Override `model_path` with
a compatible trained model before running inference.

### Run the safety supervisor

```bash
ros2 launch lunavx_safety lunavx_safety.launch.py
```

The safety node expects:

```text
/lunavx/terrain_hazards
/lunavx/rover_health
```

It publishes:

```text
/lunavx/safety_decision
```

### Run the planner

```bash
ros2 launch lunavx_planning lunavx_planning.launch.py
```

The planner expects:

```text
/map
/lunavx/safety_decision
```

It publishes:

```text
/lunavx/global_plan
```

The planner publishes only when the safety decision allows driving.

### AI training and export

The AI package contains training and export entry points. The dataset
configuration is:

```text
ros2_ws/src/lunavx_ai/config/lunavx_dataset.yaml
```

Training example:

```bash
ros2 run lunavx_ai lunavx_train \
  --data src/lunavx_ai/config/lunavx_dataset.yaml \
  --epochs 100 \
  --batch 16 \
  --device 0
```

ONNX export example:

```bash
ros2 run lunavx_ai lunavx_export \
  --weights runs/lunavx/terrain_seg/weights/best.pt \
  --format onnx \
  --simplify
```

These commands require a prepared YOLO segmentation dataset and a
compatible Ultralytics installation.

---

## 10. Validation plan and known limitations

### Proposed validation stages

1. **Software simulation**
   - Test terrain, illumination, slope, battery, thermal, communications,
     and uncertainty models.
   - Compare planned routes with shortest-path and operator-planned routes.

2. **Tabletop or outdoor analogue rover**
   - Use sand or gravel terrain with marked hazards.
   - Test camera, depth, LiDAR, IMU, wheel encoders, battery, and thermal
     telemetry.
   - Test safe-stop and communications-loss behavior.

3. **GPR and sample pipeline**
   - Evaluate GPR processing on controlled analogue subsurface targets.
   - Validate location, depth, calibration, and uncertainty metadata.
   - Compare radar indications with sample analysis.

4. **Instrument integration**
   - Test a modular analyzer on known reference samples.
   - Validate calibration, blank samples, repeat measurements, and
     conflicting evidence.

5. **Mission-level demonstration**
   - Demonstrate a complete survey, ranking, sampling, analysis, and map
     update sequence.
   - Validate the workflow with mission planners and instrument teams.

### Known limitations

- GPR maps subsurface structure and anomalies. It does not by itself prove
  water is present or mineable.
- Radar, surface sensing, and sample chemistry provide different evidence.
  They must be combined with uncertainty shown.
- The current AI model is for terrain perception, not resource detection.
- The current software does not implement GPR, drilling, sample handling,
  or sample analysis.
- The repository does not contain a trained AI model or complete dataset.
- The mission-state-machine draft is not yet connected to a ROS 2 node.
- Lunar dust, vacuum, radiation, launch loads, and thermal cycling require
  separate qualification.
- Deep permanently shadowed regions require substantially harder power,
  thermal, communications, and survival systems.
- Full autonomy from Earth is not claimed.

---

## 11. Related missions and references

LunaBot is a developing project concept informed by public lunar exploration
research. It is not a copy of another rover and does not claim to be the
first lunar resource-prospecting rover.

### JAXA LUPEX

- [LUPEX rover and instruments](https://humans-in-space.jaxa.jp/en/biz-lab/tech/lupex/)
- [LUPEX lunar polar exploration overview](https://www.exploration.jaxa.jp/e/program/lunarpolar/)

LUPEX is related prior work and a useful public benchmark for lunar polar
exploration, rover-mounted instruments, and sample analysis. LunaBot does
not own or originate those technologies.

### NASA rover-mounted lunar GPR study

- [NASA rover-mounted lunar GPR study](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/20090012408.pdf)

The NASA study is a public technical reference for rover-mounted GPR
concepts. It is not the LunaBot design or a claim that LunaBot uses the
same hardware or processing implementation.

---

## 12. Disclaimer

LunaBot is a concept and prototype for engineering and startup exploration.
It is not flight-qualified hardware, a validated lunar mission, or proof of
water detection.

All mission targets, customer assumptions, and technical capabilities
described here remain proposals until they are tested with credible
simulation, laboratory, analogue-field, and mission-partner evidence.
