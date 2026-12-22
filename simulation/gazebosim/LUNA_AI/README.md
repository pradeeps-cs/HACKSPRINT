# LUNA AI models

This folder contains the first AI model layer for the Gazebo simulation.
The models are ROS-independent and use NumPy-only inference, so they can be
tested without a live Gazebo or ROS session.

## Models

| Model | Bot subsystem | Input | Output |
|---|---|---|---|
| `DepthTerrainHazardModel` | Navigation, hazard cameras, mobility | Depth image | Hazard score, label and safe-to-drive advisory |
| `MissionSiteRanker` | Regolith handling, mission planning | Science, distance, terrain, slope, thermal, battery, comms and uncertainty | Preferred/review site score |
| `SystemHealthModel` | Power, communication, thermal, navigation | Battery, thermal, comms, localization, sensor freshness and tilt | Safe-to-operate advisory |

The depth model is connected to `/terrain/depth` in the mission supervisor.
It is advisory only; LiDAR, reference terrain and the existing safety
supervisor remain authoritative for motion.

## Train baseline weights

The included weights are deterministic synthetic baselines. They are not
flight-qualified and do not prove lunar water, terrain physics or hardware
performance.

```bash
cd LUNA_AI
python3 train.py
```

## Test

```bash
cd LUNA_AI
python3 test_models.py
```

The training script uses NumPy and generates `models/weights.json`.
