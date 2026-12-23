# LUNA BOT

## Problem Statement

Lunar south-pole exploration teams need to guide a rover across uneven, poorly lit terrain and choose a place where it can stop and drill for a subsurface sample. From a forward camera, an operator may see a rock but struggle to judge its distance or tell whether there is enough room to pass. Even when the rover reaches its waypoint, the ground under the drill may be too steep for sampling. These decisions are linked: the rover needs a clear route, a suitable stopping point, and a way for the operator to monitor the drill and retract it if needed.

Our team needs a repeatable way to test this drive-to-sample sequence before building the physical rover. LUNA BOT uses a simulated lunar south-pole environment to test how the rover responds when a planned route is blocked and how it transitions from driving to sampling once it reaches a suitable site.

## Description

LUNA BOT is a student rover prototype with a LUPEX-inspired mechanical design and a Gazebo simulation. A web dashboard lets the operator drive manually, select a waypoint, view the front camera and LiDAR, and start or cancel a center-mounted drill cycle. ROS 2 carries sensor readings and commands between Gazebo, the mission controller and the dashboard.

The mission controller uses simulated odometry for rover position and A* to plan a route on a pre-generated terrain grid. LiDAR returns can update the obstacle layer so the planner can find an alternative route. The drilling sequence checks site eligibility and whether the rover has settled before commanding feed and spindle motion. The terrain and sample readings are synthetic. Offline checks cover planning, dashboard behavior and mock drill/retract logic. Live Gazebo validation and physical drilling tests are pending.

## Key Features

- Manual driving and waypoint selection from the dashboard.
- Front RGB camera and LiDAR views that can be displayed together while driving.
- A* route planning with obstacle clearance and replanning when an obstacle blocks the route.
- Region-based sampling mode that selects the next eligible site.
- Center-mounted simulated drill with feed, spindle speed and stage displays, plus a cancel/retract control.
- Low-sun and dark simulation modes for checking operator visibility.

## Technologies Used

- **Simulation and robot models** — Gazebo Harmonic, SDF and URDF.
- **Robot communication** — ROS 2 Humble, `ros_gz_bridge` and `rosbridge_suite`.
- **Navigation and controls** — Python 3 and NumPy.
- **Dashboard** — HTML, CSS and JavaScript, with WebSocket commands and HTTP sensor feeds.

## Tools Used

- Git and GitHub for version control and distribution.
- FreeCAD for mechanical assembly inspection and STEP verification.
- Playwright and Chromium for offline dashboard testing.

## Team Members

**Team ID** — 335  
**Project ID** — HS 158  
**Faculty mentor** — Pending confirmation

| Name | Roll number | Department | Year of study | Team role |
| --- | --- | --- | --- | --- |
| Pradeep S | 7376251MZ136 | Mechatronics | Second year | Team leader |
| Danya K | 7376251EI106 | EIE | Second year | Team member |
| Sharvaesh Yuvaraj | 7376251EI147 | EIE | Second year | Team member |
| Logesh S | 7376251MZ128 | Mechatronics | Second year | Team member |
| Sanjay Kumaar M | 7376251MZ148 | Mechatronics | Second year | Team member |

## How to Run

The simulation package targets Ubuntu 22.04 with ROS 2 Humble, Gazebo Harmonic, a compatible Humble-to-Harmonic `ros_gz_bridge`, `robot_state_publisher`, `rosbridge_suite`, Python NumPy and Pillow.

1. Extract `LUNA_LUPEX_Gazebo_Complete.zip` and open a terminal in the extracted folder that contains `launch.sh`.
2. Start Gazebo, the ROS bridges, the mission controller and the dashboard with one command.

   ```bash
   bash launch.sh low_sun
   ```

3. When the launcher prints the dashboard address, open <http://127.0.0.1:8080> on the simulation computer. Use **Manual** to drive, **Map** to choose a waypoint, and **Both** to display the camera and LiDAR feeds.
4. Use `bash launch.sh dark` to start a session in the dark world. Press **Ctrl+C** in the launch terminal to stop the session.
