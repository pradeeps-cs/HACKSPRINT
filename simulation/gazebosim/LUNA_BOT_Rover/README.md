# LUNA BOT Rover

This folder contains the Gazebo rover model used by the complete simulation.

## Model contents

- Dynamic rover body and wheel assemblies.
- Four independent suspension joints.
- Drill feed and spin joints.
- Depth camera, LiDAR, IMU and odometry.
- Solar-panel, radiator, payload and rover visual meshes.
- ROS-Gazebo bridge configuration.

The model is a simulation prototype. It does not represent a flight-qualified
rover, validated lunar traction model or physical regolith interaction.

## Run with the complete simulation

Start from the parent `gazebosim` folder:

```bash
bash run.sh low_sun
```

The launcher creates a world containing this rover and starts the isolated
ROS bridge and mission-control stack.

## Standalone world launch

For a rover-only Gazebo launch:

```bash
bash launch_luna_rover.sh ../luna_south_pole_world low_sun
```

The standalone launch does not start ROS 2, the mission supervisor or the
dashboard.

## Configuration

- `model.sdf`: Gazebo model and sensors.
- `luna_rover.urdf`: robot description source.
- `bridge.yaml`: ROS-Gazebo topic mappings.
- `prepare_world.py`: inserts the rover into a lunar world.
- `flat_test.sdf`: flat terrain used for basic model checks.
