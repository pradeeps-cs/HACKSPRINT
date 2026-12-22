# LUNA Mission Control

The mission-control package supervises the Gazebo rover. It combines a fixed
terrain reference, live LiDAR, odometry, IMU, drill feedback, depth-camera AI
and a browser dashboard.

## Operation modes

- `MANUAL`: direct linear/angular drive commands.
- `AUTO`: waypoint navigation with route checking and replanning.
- `SAMPLE`: nearest reachable unsampled region selection, settling, drilling
  and synthetic sample reporting.

## Safety behavior

The supervisor:

- Stops motion when the simulation clock or sensor data stalls.
- Detects duplicate `/cmd_vel`, `/odom` and `/clock` publishers.
- Holds drill and drive commands during pause or control-link loss.
- Prevents driving while the drill is extended.
- Keeps the AI depth report advisory; LiDAR and the reference terrain remain
  authoritative for motion.

## Run

Use the top-level launcher:

```bash
cd ..
bash run.sh low_sun
```

Open `http://127.0.0.1:8080`.

## Offline tests

```bash
python3 test_navigation.py
python3 test_motion.py
python3 test_regions.py
python3 test_supervisor.py
python3 test_pause.py
```

The tests cover navigation, region selection and supervisor state transitions.
They do not validate Gazebo physics or ROS runtime behavior.
