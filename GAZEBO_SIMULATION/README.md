# LUNA LUPEX Gazebo simulation

This package contains the LUPEX rover model and meshes, lunar worlds, ROS 2 bridge configuration, mission controller, and web dashboard. The dashboard supports driving, live RGB and LiDAR, and a centered sampling drill.

## Before launch

Use Ubuntu 22.04 with ROS 2 Humble, Gazebo Harmonic and a compatible Humble-to-Harmonic `ros_gz_bridge`. The launch also uses `robot_state_publisher`, `rosbridge_suite`, Python NumPy and Pillow. If another LUNA session is running, stop it with **Ctrl+C** before starting this one.

## Launch the full simulation

Extract the ZIP, open a terminal in the extracted folder next to this README, and run:

```bash
bash launch.sh low_sun
```

From your home directory you can also extract and launch in one line if the ZIP is in Downloads:

```bash
unzip -n "$HOME/Downloads/LUNA_LUPEX_Gazebo_Complete.zip" -d "$HOME/luna-lupex-complete" && bash "$HOME/luna-lupex-complete/launch.sh" low_sun
```

The launcher starts Gazebo, the Gazebo-to-ROS bridge, the mission controller, rosbridge WebSocket, and the web server. Open <http://127.0.0.1:8080> when the terminal prints the address. Use `bash launch.sh dark` for the dark world. Press **Ctrl+C** in the launch terminal to stop the stack. The launcher prints the path to the logs.

## Drive and sample

- In **Manual**, hold W/A/S/D or a direction button to drive. Release it to stop.
- Select **Camera**, **LiDAR**, or **Both** to inspect live feeds.
- Select **Sample → Drill here** to drill below the rover after it settles on a safe site. Use **Cancel / retract** to abort.
- Select **Take next region sample** for automatic site selection and sampling.

See the [simulation README](simulation/gazebosim/README.md) for the project layout, sensor topics, drill behavior and verification details.
