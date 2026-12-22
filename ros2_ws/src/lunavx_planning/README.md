# LunaNav-X Planning Package

This package implements the first terrain-aware global planning and
replanning algorithms:

- Dijkstra: deterministic lowest-cost baseline
- A*: primary nominal global planner
- D* Lite: incremental replanning after map changes

## ROS 2 node

The planner node subscribes to:

- `/map` (`nav_msgs/OccupancyGrid`)
- `/lunavx/safety_decision`

It publishes:

- `/lunavx/global_plan` (`nav_msgs/Path`)

The path is published only when the safety supervisor allows driving.

## Pure algorithm test

```bash
python -m lunavx_planning.cli \
  --algorithm astar \
  --width 20 \
  --height 20 \
  --start 0,0 \
  --goal 19,19 \
  --blocked 5,5:5,6:5,7
```

## Run

```bash
ros2 launch lunavx_planning lunavx_planning.launch.py
```
