# LUNA Gazebo simulation

ROS 2 / Gazebo Sim lunar rover demonstration: synthetic south-pole terrain, V2 rover, region-based sampling, and the latest stability update. Includes ROS-Gazebo parameter bridge configuration and ROSBridge WebSocket dashboard (local ports 9090 and 8080).

## Layout
- `luna_south_pole_world/`: SDF worlds, terrain generator, ROS 2 launch file, package metadata and assets.
- `LUNA_BOT_Rover/`: SDF/URDF, meshes, Gazebo launch script and `bridge.yaml`.
- `LUNA_Mission_Control/`: mission controller, navigation, browser dashboard, offline tests and isolated launch.

## Run
Use the existing ROS 2 Humble installation with compatible Gazebo Harmonic / ros_gz packages, robot_state_publisher, rosbridge_suite, and Python NumPy and Pillow (sudo apt install python3-pil). The terrain generator also requires SciPy, Pillow and Matplotlib. The older world-only README describes a separate Jazzy option; the full stack scripts target Humble.

From the directory containing the downloaded ZIP, run this line once to extract and launch the full stack. Use a fresh extraction directory if you have already unpacked an older release.

```bash
unzip -n LUNA_LUPEX_Gazebo.zip -d luna-lupex && bash luna-lupex/simulation/gazebosim/run.sh low_sun
```

For subsequent launches, run this from the extracted `simulation/gazebosim` directory:

```bash
bash run.sh low_sun
# or bash run.sh dark
```

The launcher starts Gazebo, the Gazebo-to-ROS bridge, the mission supervisor, rosbridge WebSocket and the web server. When the terminal prints the URL, open http://127.0.0.1:8080 in a browser on the simulation computer. Stop earlier Gazebo/bridge/dashboard sessions first. Ctrl+C stops the isolated session. The original large terrain visual mesh, collision mesh and texture are included; the startup script regenerates them from the seeded generator if missing. Use `python3 luna_south_pole_world/scripts/generate_terrain.py` to generate them independently before world-only launch.

The terrain is a synthetic analog, not a measured lunar elevation dataset. The mission uses an offline terrain reference, not a validated SLAM system. Live Gazebo/ROS tests and lunar physics have not been validated by this repository packaging.

## LUPEX rover and center drill

The CAD-based rover visuals fit the original 1.673 × 1.530 × 1.746 m envelope in the neutral pose. The crawler housings follow the original suspension. The contact cylinders still drive the simulated rover. The LiDAR and camera stay at their original mounting coordinates.

The drill passes through a center deck opening. The carriage and auger follow the existing feed and spindle joints. Sampling records the center drill axis beneath the rover. The reported regolith values are synthetic. The auger motion is simulated without a drill-to-soil contact model.

- Select **Sample → Drill here** to use the rover’s current position. The rover must settle on a safe, level site in an unsampled region.
- Select **Take next region sample** to drive to the next eligible region and drill.
- The dashboard shows the drill axis coordinates, feed, spindle RPM and stage. Use **Cancel / retract** to abort a cycle.

The offline tests checked mesh references, the visual envelope, preserved physics and sensor configuration, the centered sampling sequence and browser controls. Live Gazebo rendering and motion remain to be tested on the simulation computer.

## Driving with live sensors

Select **Camera** for the forward 640 × 360 RGB sensor (10 Hz simulation time, 15° downward), **LiDAR** for the 720-ray scan, or **Both** for simultaneous views. Switch to **Map** to choose waypoints. View changes leave the driving mode unchanged. Hold W/A/S/D or a direction button and release to stop. The arrow at the center of the scan points forward. Red returns are within 2 m. The raw display includes small rocks that navigation may filter out.

The local dashboard serves JPEG and JSON from a separate ROS subscriber. The browser requests only visible feeds. A blank panel means no recent frame arrived within 1.5 seconds. Stop driving if visibility is lost. A live picture alone does not establish that the control link is ready. Pausing Gazebo or slow rendering may cause a timeout.

## Verification report

Offline checks passed for both prepared world files, sensor plugins and topic mappings, XML parsing, Python compilation, shell and JavaScript syntax, terrain validation, and all five existing Python test scripts. The browser check used synthetic messages and a mocked command function in Chromium at desktop and mobile widths. It covered JPEG display, scan projection, invalid ranges, stale data, view selection and forward/release commands. Run python3 check_views.py from LUNA_Mission_Control with Playwright and Chromium installed to repeat it.

The ROS bridge now exits if either the robot state publisher or parameter bridge exits. Manual drive input clears when the dashboard loses readiness. Historical subfolder install guides refer to other packages. Use the launch command above.

## Live checks still required

ROS 2 and Gazebo were unavailable in the test workspace. On the simulation computer, launch low_sun and wait for Ready. In another terminal run the following, using Ctrl+C after each rate measurement.

~~~bash
source /opt/ros/humble/setup.bash
source ~/.cache/luna_bot/session.env
ros2 topic hz /luna/front/image_raw
ros2 topic hz /scan
~~~

Check that Both shows moving terrain and changing scan returns during a slow turn. Release the controls and verify zero speed. Test emergency stop, reset, pause, resume, and reconnect while stationary. Repeat in dark mode to check illumination. Check the session log directory printed at startup if feeds are missing. Actual rendering performance, field of view, motion stability and bridge compatibility remain unverified.
