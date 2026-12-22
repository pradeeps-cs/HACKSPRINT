# LunaNav-X AI Perception Package

This ROS 2 package provides the first custom AI model for LunaNav-X:
YOLO11n-seg fine-tuned to identify lunar terrain hazards.

## Classes

- `boulder`
- `crater_rim`
- `steep_slope`
- `safe_soil`
- `fiducial`

The model detects terrain hazards. It does **not** claim that ice or
volatiles are present; those require corroborating orbital and instrument
data.

## Install

```bash
cd ros2_ws
colcon build --packages-select lunavx_ai
source install/setup.bash
pip install ultralytics
```

## Train

Prepare the dataset in YOLO segmentation format, then:

```bash
ros2 run lunavx_ai lunavx_train \
  --data src/lunavx_ai/config/lunavx_dataset.yaml \
  --epochs 100 --batch 16 --device 0
```

## Export

```bash
ros2 run lunavx_ai lunavx_export \
  --weights runs/lunavx/terrain_seg/weights/best.pt \
  --format onnx --simplify
```

For Jetson TensorRT:

```bash
ros2 run lunavx_ai lunavx_export \
  --weights runs/lunavx/terrain_seg/weights/best.pt \
  --format engine --half
```

## Run

```bash
ros2 launch lunavx_ai lunavx_vision.launch.py
```

The node subscribes to `/camera/image_raw` and publishes a JSON report to
`/lunavx/terrain_hazards`. The report contains detections, confidence,
hazard score, and `safe_to_drive`.
