> **Packaged simulation** — Follow [the main README](../README.md) for launch and dependencies. The historical installer instructions below refer to separate archives.

# LUNA BOT Upgrade V2
Stop old Gazebo and all current ROS/dashboard terminals first. Extract into Downloads, then:
```bash
cd ~/Downloads/LUNA_BOT_Upgrade_V2
bash install_v2.sh
```
Old folders are renamed with timestamp backups. Your lunar terrain folder remains unchanged. Original sample logs are retained in the old mission folder backup.
Launch in three separate terminals:
```bash
cd ~/Downloads/LUNA_BOT_Rover
bash launch_luna_rover.sh
```
```bash
cd ~/Downloads/LUNA_BOT_Rover
bash start_ros.sh
```
```bash
cd ~/Downloads/LUNA_Mission_Control
bash launch_dashboard.sh
```
Open http://127.0.0.1:8080. Restart the lunar simulation at spawn before starting mission_node, because odometry is aligned to the known spawn (-38,-28). One browser controller only. Use localhost, not an Internet-exposed port.

## New features
- Three modes: manual, automatic waypoint navigation, sample.
- Route computed once; advances along waypoints. Replanning only when route-blocking sensor/reference obstacle, serious route deviation, or close forward obstruction persists 2.5 wall seconds, with a minimum 6 s interval. Persistent high horizontal LiDAR hits are fused on the reference grid; known traversable low-rock endpoints ignored only for this synthetic world. Terrain reference uses a 16 degree slope limit and static obstacle clearance, with estimated rock protrusion <=16 cm allowed. Not a validated climbing capability.
- Four independent spring-damper vertical suspension joints, +/- 100/160 mm travel, 550 N/m nominal stiffness, 32 N-s/m damping; each wheel retains driven revolute joint. Physics remains lunar gravity 1.62 m/s², integration step 0.002 s.
- Sample mode requires stationary rover and reasonably level site (tilt <=10 degrees), and joint feedback. Drill spin up, downfeed to 400 mm, collect, retract; abort retracts; emergency stop holds and stops spinner; reset retracts. Driving interlocked while drill is extended. Drill auger has a rotating visual helix; bit does not collide with regolith (visual penetration, not granular physics). Sample report includes synthetic mass, ice weight fraction and temperature; stroke and RPM based on joint feedback; estimated penetration is simplified, not measured. Records in samples.json.
- Top speed buttons request Gazebo physics real_time_factor 1/2/4 without changing max step size or gravity. Actual factor displayed from /clock. Faster-than-real-time depends on hardware and simulator service support; may not reach the target. Sample stage durations use simulation time; safety watchdog uses wall time.
- Frontend uses rosbridge websocket -> ROS2 mission supervisor -> ros_gz_bridge -> Gazebo. ROS bridge uses /luna/drill/feed_cmd and /luna/drill/spin_cmd (Float64) and /joint_states. 
- No Nav2 or SLAM or physical water chemistry; depth camera not fused. Ground-truth terrain used as reference for demonstration. Do not use on actual hardware.
## First test
1. Manual mode: drive slowly and inspect suspension mm values.
2. Automatic: select X=-38, Y=-25, navigate. Check revision counter remains 1 unless route truly blocked.
3. After arrival, select Sample, press Start drilling & sample. Observe spindle RPM and 400 mm feed, then retract and sample report.
4. Click 2x / 4x and check actual displayed sim factor. If rejected, inspect `gz service -l | grep set_physics`.
Offline XML/mesh/URDF, scripts, planner and simulated logic checks only: live Gazebo and ROS runtime are not available in creator environment. Verify joint motion and safe contact in Gazebo first.
