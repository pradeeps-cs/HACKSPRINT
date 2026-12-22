from __future__ import annotations

import rclpy
from lunavx_msgs.msg import (
    RoverHealth,
    SafetyDecision,
    TerrainHazard,
)
from rclpy.node import Node


class LunaVXSafetyNode(Node):
    def __init__(self) -> None:
        super().__init__("lunavx_safety")

        self.declare_parameter("terrain_topic", "/lunavx/terrain_hazards")
        self.declare_parameter("health_topic", "/lunavx/rover_health")
        self.declare_parameter("decision_topic", "/lunavx/safety_decision")
        self.declare_parameter("slope_limit_degrees", 15.0)
        self.declare_parameter("minimum_obstacle_clearance_m", 0.25)
        self.declare_parameter("maximum_localization_covariance", 1.0)
        self.declare_parameter("minimum_battery_reserve_percent", 20.0)
        self.declare_parameter("minimum_return_reserve_percent", 35.0)
        self.declare_parameter("maximum_battery_temperature_c", 45.0)
        self.declare_parameter("maximum_electronics_temperature_c", 70.0)
        self.declare_parameter("require_communications_for_drive", False)
        self.declare_parameter("decision_rate_hz", 5.0)

        terrain_topic = str(self.get_parameter("terrain_topic").value)
        health_topic = str(self.get_parameter("health_topic").value)
        decision_topic = str(self.get_parameter("decision_topic").value)

        self.latest_terrain: TerrainHazard | None = None
        self.latest_health: RoverHealth | None = None

        self.create_subscription(
            TerrainHazard,
            terrain_topic,
            self._terrain_callback,
            10,
        )
        self.create_subscription(
            RoverHealth,
            health_topic,
            self._health_callback,
            10,
        )
        self.publisher = self.create_publisher(
            SafetyDecision,
            decision_topic,
            10,
        )

        rate = float(self.get_parameter("decision_rate_hz").value)
        self.create_timer(1.0 / rate, self._publish_decision)

    def _terrain_callback(self, message: TerrainHazard) -> None:
        self.latest_terrain = message

    def _health_callback(self, message: RoverHealth) -> None:
        self.latest_health = message

    def _publish_decision(self) -> None:
        decision = SafetyDecision()
        decision.header.stamp = self.get_clock().now().to_msg()

        if self.latest_terrain is None:
            decision.safe_to_drive = False
            decision.safe_to_observe = False
            decision.safe_to_return = False
            decision.hard_limit_violation = True
            decision.stop_reason = "waiting for terrain perception"
            self.publisher.publish(decision)
            return

        if self.latest_health is None:
            decision.safe_to_drive = False
            decision.safe_to_observe = False
            decision.safe_to_return = False
            decision.hard_limit_violation = True
            decision.stop_reason = "waiting for rover health"
            self.publisher.publish(decision)
            return

        decision = self._evaluate(
            self.latest_terrain,
            self.latest_health,
        )
        decision.header.stamp = self.get_clock().now().to_msg()
        self.publisher.publish(decision)

    def _evaluate(
        self,
        terrain: TerrainHazard,
        health: RoverHealth,
    ) -> SafetyDecision:
        decision = SafetyDecision()
        violations: list[str] = []

        if not terrain.safe_to_drive:
            violations.append("terrain hazard")

        if health.hard_limit_violation:
            violations.append(health.stop_reason or "rover health limit")

        slope_limit = float(
            self.get_parameter("slope_limit_degrees").value
        )
        if health.slope_angle > slope_limit:
            violations.append("slope limit")

        obstacle_limit = float(
            self.get_parameter("minimum_obstacle_clearance_m").value
        )
        if health.obstacle_clearance < obstacle_limit:
            violations.append("obstacle clearance")

        covariance_limit = float(
            self.get_parameter("maximum_localization_covariance").value
        )
        if health.localization_covariance > covariance_limit:
            violations.append("localization covariance")

        battery_reserve = float(
            self.get_parameter("minimum_battery_reserve_percent").value
        )
        if health.state_of_charge < battery_reserve:
            violations.append("battery reserve")

        battery_temp_limit = float(
            self.get_parameter("maximum_battery_temperature_c").value
        )
        if health.battery_temperature > battery_temp_limit:
            violations.append("battery temperature")

        electronics_temp_limit = float(
            self.get_parameter("maximum_electronics_temperature_c").value
        )
        if health.electronics_temperature > electronics_temp_limit:
            violations.append("electronics temperature")

        communications_required = bool(
            self.get_parameter("require_communications_for_drive").value
        )
        if communications_required and not health.communication_available:
            violations.append("communications policy")

        decision.hard_limit_violation = bool(violations)
        decision.stop_reason = "; ".join(violations) or "nominal"
        decision.safe_to_drive = not violations

        decision.safe_to_observe = (
            decision.safe_to_drive
            and terrain.hazard_score <= 0.70
        )

        return_reserve = float(
            self.get_parameter("minimum_return_reserve_percent").value
        )
        decision.safe_to_return = (
            not health.hard_limit_violation
            and health.state_of_charge >= return_reserve
            and health.battery_temperature <= battery_temp_limit
            and health.electronics_temperature <= electronics_temp_limit
        )
        return decision


def main(args: list[str] | None = None) -> None:
    rclpy.init(args=args)
    node = LunaVXSafetyNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
