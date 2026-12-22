# LunaNav-X ROS 2 Interfaces

This package defines the typed ROS 2 messages shared by LunaNav-X packages.

## Messages

### `TerrainHazard`

Published by the custom YOLO11 segmentation node.

- `labels`: detected terrain classes
- `confidences`: model confidence values
- `risk_scores`: configured risk for each class
- `mask_area_ratios`: segmentation mask area relative to image
- `boxes_xyxy`: flattened detection boxes
- `hazard_score`: overall perception hazard score
- `safe_to_drive`: perception-level safe-drive result

The perception result is advisory. The safety supervisor remains responsible
for the final rover motion decision.

### `RoverHealth`

Carries battery, thermal, localization, communications, and hard-limit state.

### `ProspectingEvidence`

Carries a location, sensor sources, evidence values, confidence, and
corroboration status for a candidate survey point.

### `SafetyDecision`

Published by the safety supervisor.

- `safe_to_drive`: final motion decision
- `safe_to_observe`: final payload/observation decision
- `safe_to_return`: final return-path decision
- `hard_limit_violation`: whether a hard limit was crossed
- `stop_reason`: explicit reason for the decision

### `MissionState`

Published by the mission state machine:

- `state`: current mission state
- `reason`: reason for the current transition
- `goal_id`: active goal identifier

### `MissionCommand`

Accepted by the mission state machine:

- `command`: `START`, `OBSERVE`, `RETURN`, `PAUSE`, `RESUME`, or `STOP`
- `goal_id`: target goal identifier
