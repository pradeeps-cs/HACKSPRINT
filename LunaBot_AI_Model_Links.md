# LunaBot Customizable AI Model Link Pack

## Recommended "right" first model

Use **YOLO11n-seg** as the customizable perception model:

- [Ultralytics YOLO11 repository](https://github.com/ultralytics/ultralytics)
- [YOLO11n-seg pretrained weights](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n-seg.pt)
- [YOLO11 segmentation documentation](https://docs.ultralytics.com/tasks/segment/)
- [YOLO11 training documentation](https://docs.ultralytics.com/modes/train/)

Fine-tune this model for the classes:

```text
boulder
crater_rim
safe_soil
```

The custom model should be trained on lunar-like imagery, then exported to:

```text
best.pt     # PyTorch training/inference
best.onnx   # Portable edge inference
best.engine # TensorRT on Jetson
```

Example training/export:

```python
from ultralytics import YOLO

model = YOLO("yolo11n-seg.pt")
model.train(
    data="lunabot.yaml",
    epochs=100,
    imgsz=640,
    batch=16,
    device=0,
)
model.export(format="onnx", imgsz=640, simplify=True)
model.export(format="engine", imgsz=640, half=True)
```

## Lunar training datasets

- [Artificial Lunar Landscape Dataset](https://www.kaggle.com/datasets/romainpessia/artificial-lunar-rocky-landscape-dataset)
- [NASA Open Data](https://data.nasa.gov/)
- [NASA Lunar Data Catalog](https://www.lroc.asu.edu/data/)

Use the Kaggle dataset for initial lunar terrain segmentation. Add 200-500
images from your own sand/gravel testbed to improve real-camera performance.

## ROS 2 integration

- [YOLO ROS 2 bridge](https://github.com/AI4ROS/yolo_ros)
- [ROS 2 Navigation/Nav2](https://github.com/ros-navigation/navigation2)
- [RTAB-Map ROS 2 SLAM](https://github.com/introlab/rtabmap_ros)
- [Elevation Mapping CuPy](https://github.com/leggedrobotics/elevation_mapping_cupy)

The recommended data flow is:

```text
Camera -> YOLO11n-seg -> mask/3D obstacle -> Nav2 costmap
Stereo/LiDAR/IMU -> RTAB-Map -> 3D map/localization
Depth/point cloud -> elevation_mapping_cupy -> slope/roughness map
```

## Mission decision and control

- [BehaviorTree.CPP](https://github.com/BehaviorTree/BehaviorTree.CPP)
- [py_trees_ros](https://github.com/splintered-reality/py_trees_ros)

Use a behavior tree for the mission sequence:

```text
Explore -> Detect target -> Stop -> Verify -> Drill -> Log -> Resume
```

Safety gates should remain explicit:

```text
Slope limit
Obstacle clearance
Localization confidence
Battery reserve
Thermal limit
Communications policy
```

## RL terrain training

- [NVIDIA Isaac Lab](https://github.com/isaac-sim/IsaacLab)
- [Isaac Lab documentation](https://isaac-sim.github.io/IsaacLab/)

Use Isaac Lab only for a custom rough-terrain driving/climbing policy.
Keep the normal mission planner and safety gates outside the RL model.

## Custom model configuration

Create `lunabot.yaml`:

```yaml
path: ./lunabot_dataset
train: images/train
val: images/val

names:
  0: boulder
  1: crater_rim
  2: safe_soil
```

For a physical rover, the first deployment target should be:

- Jetson Orin Nano/NX: `best.engine`
- Laptop GPU: `best.pt` or `best.onnx`
- CPU-only test: `best.onnx`

The most practical first model is **YOLO11n-seg**, not a single giant
"lunar autonomy" neural network. The complete system combines this custom
vision model with ROS 2, SLAM, Nav2, terrain mapping, and explicit safety
logic.
