# LunaNav-X Safety Supervisor

The `lunavx_safety` package enforces explicit hard limits around the
perception model and rover telemetry.

It subscribes to:

- `/lunavx/terrain_hazards`
- `/lunavx/rover_health`

It publishes:

- `/lunavx/safety_decision`

The safety decision contains:

- `safe_to_drive`
- `safe_to_observe`
- `safe_to_return`
- `hard_limit_violation`
- `stop_reason`

## Hard limits

The configured limits are:

- Maximum slope
- Minimum obstacle clearance
- Maximum localization covariance
- Minimum battery reserve
- Minimum return battery reserve
- Maximum battery temperature
- Maximum electronics temperature
- Optional communications requirement

The safety supervisor is intentionally separate from the YOLO perception
model. A model result can be advisory, but this node decides whether the
rover may move, observe, or return.

## Run

```bash
ros2 launch lunavx_safety lunavx_safety.launch.py
```
