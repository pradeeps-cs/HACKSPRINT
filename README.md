# LunaNav-X

An Intelligent Autonomous Navigation and Habitat Support System for Lunar Environments

## Problem Statement

Sustained human and robotic presence at the Lunar South Pole requires utilizing local resources—such as water ice trapped inside Permanently Shadowed Regions (PSRs)—and maintaining safe surface habitats. However, PSRs and polar lunar terrains present extreme operational hazards: temperatures plunging to $25\text{ K}$ ($-248^\circ\text{C}$), total darkness paired with blinding low-angle solar glare on crater rims, steep slopes ($>30^\circ$) with abrasive regolith, zero GPS, and frequent communication blackouts. Conventional shortest-path navigation algorithms fail in these environments because they ignore battery depletion and thermal decay, leading to irreversible freezing or power loss. Future lunar mission planners, astronauts, and habitat operators lack an integrated, constraint-aware autonomous system capable of safely navigating these extremes while supporting base logistics, inspection, and crew safety.

## Description

LunaNav-X is a modular, terrestrial lunar-analogue autonomous robotics and mission-planning platform built on ROS 2 and Gazebo, designed to evolve into a physical rover testbed. Expanding upon the LunaBot thermal-aware prospecting architecture, LunaNav-X fuses real lunar orbital datasets (NASA LRO/LOLA elevation, Diviner thermal maps, LROC imagery, and ISRO Chandrayaan-1/2 Mini-SAR and DFSAR ice-signature data) with real-time onboard sensor telemetry (LiDAR, IMU, stereo/thermal cameras, and wheel encoders).

Instead of simply finding the shortest geometric route, the LunaNav-X Constraints Engine continuously calculates a survival-feasible trajectory by coupling spatial pathfinding with battery state-of-charge, payload mass, and thermal decay models—guaranteeing the rover can escape cryogenic shadows and return to sunlit charging ridges. Beyond resource prospecting, LunaNav-X supports end-to-end lunar habitat operations through autonomous material haulage, multi-rover swarm relay coordination, external habitat structural inspection, astronaut EVA safety routing, and autonomous site grading.

## Key Features

* **Thermal- and Energy-Aware Safe-Return Path Planning:** Dynamically evaluates terrain slope, illumination maps, battery budget, and $25\text{ K}$ thermal limits to guarantee safe return to sunlit charging zones before critical freezing or power depletion.

* **Multi-Tier Orbital-to-Surface Data Fusion:** Ingests NASA LRO (LOLA/Diviner/LROC) and ISRO Chandrayaan-2 (DFSAR) orbital priors to generate multi-layered traversability and probabilistic resource-potential maps.

* **Dynamic Habitat Logistics & ISRU Haulage:** Adapts energy and thermal consumption models in real time based on variable regolith/ice cargo loads and executes precision fiducial-guided docking at habitat hoppers and landing pads.

* **Multi-Agent Swarm & Blackout Relay Logic:** Coordinates heterogeneous Scout and Hauler rovers using store-and-forward logging and multi-hop communication relays to overcome line-of-sight blackouts inside doubly shadowed craters.

* **External Habitat Structural Inspection & Dust Mitigation:** Uses 3D LiDAR point-cloud differencing and thermal imaging to detect habitat hull anomalies, micrometeoroid damage, or dust accumulation on solar arrays and radiators.

* **Astronaut EVA Navigation & Emergency Rescue Support:** Integrates simulated spacesuit consumable limits ($O_2$, thermal, power) into route planning to guide crew along safe corridors and enable autonomous tow/rescue operations.

* **Autonomous Site Preparation & Regolith Shielding:** Plans closed-loop grading trajectories to clear landing pads and construct protective regolith berms against radiation and rocket plume ejecta.

## Technologies Used

* **Robotics & Autonomy Middleware:** ROS 2 (Humble/Iron), Nav2, SLAM Toolbox, Behavior Trees (`BehaviorTree.CPP`)

* **Simulation & Digital Twin:** Gazebo, RViz2, LuSNAR Lunar Simulation Assets

* **Programming Languages:** Python, C++

* **Data Processing & Mapping:** NumPy, SciPy, OpenCV, PCL (Point Cloud Library), GDAL / Rasterio (for LRO LOLA/Diviner DEM & thermal processing)

* **Embedded & Hardware Interface (Physical Testbed):** Ubuntu Linux, micro-ROS, ESP32 / STM32 firmware

## Tools Used

* **IDE & Code Editors:** Visual Studio Code

* **Version Control:** Git and GitHub

* **Simulation & Visualization:** Gazebo, RViz2, Foxglove Studio

* **Design & Documentation:** Figma, Draw.io / Lucidchart, Markdown

## Team Members

| Name | Roll Number | Role |
| :--- | :--- | :--- |
| Pradeep S | 7376251MZ136 | Team Lead, Constraints Engine & Mission Planning |
| Sharvaesh Yuvaraj | 7376251EI147 | ROS 2 Navigation |
| Sanjaykumaar M | 7376251MZ148 | Orbital Data Fusion & Thermal/Energy Modeling |
| Danya K | 7376251EI106 | Embedded Systems, Hardware Prototype & Docs |
| Logesh S | 7376251MZ128 | Embedded Systems, SLAM & Gazebo Simulation |

## How to Run

To be added

*(Repository: `https://github.com/pradeeps-cs/HACKSPRINT.git` — Detailed `git clone`, `colcon build`, and `ros2 launch` instructions will be updated once the ROS 2 workspace is pushed.)*