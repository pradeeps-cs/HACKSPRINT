# LunaBot rover subsystems and structure

This document explains the rover subsystem table supplied for LunaBot,
connects it to the current Gazebo implementation, and records the data and AI
models associated with each subsystem.

The official JAXA images below are public reference renders. They are not
live lunar sensor captures and are not a LunaBot hardware design.

## 1. Rover architecture reference

The official LUPEX overview identifies these main subsystems:

| Subsystem | Main components |
|---|---|
| Power | Flat-shape unfolding solar array, Li-OH batteries |
| Communication | X-band, S-band or Wi-Fi, high-gain antenna, low-gain antenna |
| Mobility | 4-legged crawler, four-wheel independent steering mechanism |
| Regolith handling | 1.5 m Earth auger |
| Thermal | Radiators on top, looped heat pipes |
| Navigation | Navigation camera, hazard cameras, lights, IMU, star tracker |

![LUPEX subsystem overview](../datasets/rover_subsystems/images/source/img_overview01.png)

Source: [JAXA LUPEX overview](https://humans-in-space.jaxa.jp/en/biz-lab/tech/lupex/).
Credit: `(c) JAXA`.

## 2. Subsystem details

### Power

**Components:** flat-shape unfolding solar array and Li-OH batteries.

**Why it exists:** generate and store energy for long-duration polar
operations, including the rover, heaters, instruments and communications.

**Where it is used:** solar-array deployment, battery charging, energy
allocation, safe shutdown and return-energy planning.

**Data to collect:** solar-array voltage/current, battery voltage/current,
state of charge, reserve energy, charge/discharge limits and temperature.

**AI use:** `SystemHealthModel` can evaluate battery and energy margins once
real telemetry is available.

**Current LunaBot simulation:** the rover has visual solar-panel geometry,
but no real power telemetry or battery-state model.

### Communication

**Components:** X-band, S-band or Wi-Fi, high-gain antenna and low-gain
antenna.

**Why it exists:** transfer commands, telemetry, science products and health
information; provide a fallback when a high-gain link is unavailable.

**Where it is used:** mission-control link, operator intervention, science
data transfer, communications-loss behavior and safe-stop policy.

**Data to collect:** RSSI, packet loss, latency, link margin, antenna pointing,
data rate and available communications windows.

**AI use:** `SystemHealthModel` can use communications margin as an
operational-health feature.

**Current LunaBot simulation:** the rover has a visual antenna, but no
communications model or link-quality telemetry.

### Mobility

**Components:** 4-legged crawler and four-wheel independent steering
mechanism.

**Why it exists:** move over loose regolith, slopes and obstacles while
maintaining a stable pose and controllable steering.

**Where it is used:** waypoint navigation, obstacle avoidance, slope
handling, wheel-current monitoring and safe-stop behavior.

**Data to collect:** wheel encoders, motor current, wheel speed, suspension
travel, slip, tilt, odometry, LiDAR and terrain slope.

**AI use:** the depth terrain model provides advisory hazard classification;
the mission supervisor uses LiDAR and reference terrain for authoritative
motion decisions.

**Current LunaBot simulation:** four driven wheels, four independent
suspension joints, odometry, `/cmd_vel`, LiDAR and IMU are implemented.
The model is not validated for lunar traction or regolith interaction.

### Regolith handling

**Components:** 1.5 m Earth auger.

**Why it exists:** access subsurface regolith, collect a sample and preserve
depth and location metadata for later analysis.

**Where it is used:** selected sampling regions, drill deployment, feed,
sample collection, retraction and instrument handoff.

**Data to collect:** feed depth, RPM, torque, motor current, penetration
force, sample depth, location, timestamp and handling status.

**AI use:** `MissionSiteRanker` can rank candidate sites using science,
terrain, slope, thermal, battery, communications and uncertainty features.

**Current LunaBot simulation:** drill feed/spin joints, retraction logic,
synthetic sample reports and region selection are implemented. The drill does
not interact with granular regolith and the sample values are not assay data.

### Thermal

**Components:** radiators on top and looped heat pipes.

**Why it exists:** reject heat from electronics and batteries and keep
components within their operating range in a low-temperature polar
environment.

**Where it is used:** battery charging, electronics operation, sampling,
shadow entry, heater control and survival mode.

**Data to collect:** battery and electronics temperatures, heater state,
radiator temperature, solar heating, shadow duration and thermal margin.

**AI use:** `SystemHealthModel` can evaluate thermal margin and safe operation
once real thermal telemetry exists.

**Current LunaBot simulation:** radiator visuals exist, but no thermal
physics or temperature telemetry is implemented.

### Navigation

**Components:** navigation camera, hazard cameras, lights, IMU and star
tracker.

**Why it exists:** estimate pose, recognize terrain hazards, illuminate
dark regions and maintain localization confidence.

**Where it is used:** camera perception, depth sensing, LiDAR fusion,
odometry, attitude estimation, localization, route planning and safe-stop.

**Data to collect:** RGB/depth frames, camera calibration, LiDAR scans,
IMU samples, star-tracker attitude, pose covariance and sensor freshness.

**AI use:** `DepthTerrainHazardModel` processes depth imagery. A future
YOLO11 model can classify terrain hazards from labeled camera images.

**Current LunaBot simulation:** depth camera, LiDAR, IMU and odometry are
bridged to ROS 2. The current depth model is advisory and is not a validated
SLAM or localization system.

## 3. Rover structure

The official views show the folded solar array, mast-mounted instruments,
regolith-handling hardware, deck, wheels and the overall chassis arrangement.

![LUPEX rover structure](../datasets/rover_subsystems/images/source/img_overview02.png)

The current Gazebo rover uses a dynamic body, four wheels, four suspension
joints, drill feed/spin joints, depth camera, LiDAR, IMU and odometry.

The current model is a software integration prototype. It does not validate
flight structure, launch loads, radiation, dust, vacuum, wheel traction or
regolith physics.

## 4. Science and sample instruments

The JAXA equipment image identifies the following mission instruments:

1. Resource Investigation Water Analyzer (REIWA), Lunar Thermogravimetric
   Analyzer (LTGA), Triple-reflection Reflectron (TRITON), Aquatic Detector
   using Optical Resonance (ADORE), and ISRO Sample Analysis Package (ISAP).
2. Advanced Lunar Imaging Spectrometer (ALIS).
3. Neutron Spectrometer (NS).
4. Exospheric Mass Spectrometer for LUPEX (EMS-L).
5. Ground-Penetrating Radar (GPR).
6. Mid-Infrared Imaging Spectrometer (MIR).
7. Permittivity and Thermophysical Investigation for Moon's Aquatic Scout
   (PRATHIMA).

![LUPEX equipment](../datasets/rover_subsystems/images/source/img_equipment.jpg)

These instruments are reference context. LunaBot does not currently contain
GPR processing, a volatile-analysis instrument or a calibrated sample assay.

## 5. Dataset and AI model

The labeled proof-of-concept dataset is under
[`datasets/rover_subsystems`](../datasets/rover_subsystems/README.md).

It contains official JAXA reference images, crop boxes, generated labels,
training/validation images and a YOLO11n classification training script.

The model is intended only to recognize the visual subsystem categories in
the reference images. It does not identify water, ice, volatile resources or
real rover faults.

## 6. Current implementation mapping

| Reference subsystem | Current Gazebo implementation | Current limitation |
|---|---|---|
| Power | Solar-panel visual geometry | No battery or power telemetry |
| Communication | Antenna visual geometry | No radio or link-quality model |
| Mobility | Four wheels, suspension, `/cmd_vel`, odometry | No validated lunar traction |
| Regolith handling | Drill feed/spin joints and sample workflow | No granular regolith or physical assay |
| Thermal | Radiator visual geometry | No thermal physics |
| Navigation | Depth camera, LiDAR, IMU, odometry | No validated SLAM or star tracker |
| Rover structure | Dynamic Gazebo rover model | No flight structural validation |
| Science instruments | Synthetic sample-report fields | No GPR or volatile analyzer |

## 7. Required evidence before production use

Before a subsystem model is used for real rover decisions:

1. Collect synchronized real camera, depth, LiDAR and pose data.
2. Label independent terrain sequences, not adjacent frames.
3. Calibrate sensors and record units and uncertainty.
4. Add real battery, thermal and communications telemetry.
5. Validate drill force, torque, sample depth and instrument calibration.
6. Test false-positive and false-negative rates on held-out hardware sessions.
7. Keep safety decisions in an independent controller or safety supervisor.
