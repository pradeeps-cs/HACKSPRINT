from __future__ import annotations

import rclpy
from geometry_msgs.msg import PoseStamped
from lunavx_msgs.msg import SafetyDecision
from nav_msgs.msg import OccupancyGrid, Path
from rclpy.node import Node

from .astar import astar
from .dstar_lite import DStarLite
from .grid_map import GridCell, GridMap


class LunaVXPlannerNode(Node):
    def __init__(self) -> None:
        super().__init__("lunavx_planner")

        self.declare_parameter("map_topic", "/map")
        self.declare_parameter("safety_topic", "/lunavx/safety_decision")
        self.declare_parameter("path_topic", "/lunavx/global_plan")
        self.declare_parameter("start_x", 0)
        self.declare_parameter("start_y", 0)
        self.declare_parameter("goal_x", 10)
        self.declare_parameter("goal_y", 10)
        self.declare_parameter("blocked_threshold", 50)

        map_topic = str(self.get_parameter("map_topic").value)
        safety_topic = str(self.get_parameter("safety_topic").value)
        path_topic = str(self.get_parameter("path_topic").value)

        self.grid: GridMap | None = None
        self.previous_data: list[int] | None = None
        self.latest_safety: SafetyDecision | None = None
        self.cached_path: list[GridCell] | None = None
        self.dstar: DStarLite | None = None
        self.map_header = None
        self.map_resolution = 1.0
        self.map_origin_x = 0.0
        self.map_origin_y = 0.0

        self.create_subscription(
            OccupancyGrid,
            map_topic,
            self._map_callback,
            10,
        )
        self.create_subscription(
            SafetyDecision,
            safety_topic,
            self._safety_callback,
            10,
        )
        self.path_publisher = self.create_publisher(Path, path_topic, 10)

    def _map_callback(self, message: OccupancyGrid) -> None:
        width = int(message.info.width)
        height = int(message.info.height)
        data = [int(value) for value in message.data]
        threshold = int(self.get_parameter("blocked_threshold").value)

        self.map_header = message.header
        self.map_resolution = float(message.info.resolution)
        self.map_origin_x = float(message.info.origin.position.x)
        self.map_origin_y = float(message.info.origin.position.y)

        if (
            self.grid is None
            or width != self.grid.width
            or height != self.grid.height
        ):
            self.grid = GridMap.from_occupancy_data(
                width,
                height,
                data,
                blocked_threshold=threshold,
            )
            self.previous_data = data
            self.dstar = None
            self._create_initial_plan()
            return

        if self.previous_data is None or data == self.previous_data:
            return

        changed_cells = [
            (index % width, index // width)
            for index, (old, new) in enumerate(
                zip(self.previous_data, data)
            )
            if old != new
        ]
        self.grid.blocked = {
            (index % width, index // width)
            for index, value in enumerate(data)
            if value >= threshold
        }
        self.previous_data = data

        if self.dstar is not None:
            self.cached_path = self.dstar.replan(
                changed_cells=changed_cells
            )
        self._publish_cached_path()

    def _create_initial_plan(self) -> None:
        if self.grid is None:
            return

        start = self._start_cell()
        goal = self._goal_cell()
        if not self.grid.is_valid(start) or not self.grid.is_valid(goal):
            self.get_logger().error(
                "Configured start or goal is blocked or outside the map."
            )
            return
        self.cached_path = astar(self.grid, start, goal)
        self.dstar = DStarLite(self.grid, start, goal)
        self._publish_cached_path()

    def _safety_callback(self, message: SafetyDecision) -> None:
        self.latest_safety = message
        self._publish_cached_path()

    def _publish_cached_path(self) -> None:
        if self.map_header is None:
            return
        if self.latest_safety is None or not self.latest_safety.safe_to_drive:
            return
        if self.cached_path is None:
            self.get_logger().warning("No feasible global route.")
            return

        output = Path()
        output.header = self.map_header
        output.header.stamp = self.get_clock().now().to_msg()

        for cell in self.cached_path:
            pose = PoseStamped()
            pose.header = output.header
            pose.pose.position.x = (
                self.map_origin_x + (cell[0] + 0.5) * self.map_resolution
            )
            pose.pose.position.y = (
                self.map_origin_y + (cell[1] + 0.5) * self.map_resolution
            )
            pose.pose.position.z = 0.0
            pose.pose.orientation.w = 1.0
            output.poses.append(pose)

        self.path_publisher.publish(output)

    def _start_cell(self) -> GridCell:
        return (
            int(self.get_parameter("start_x").value),
            int(self.get_parameter("start_y").value),
        )

    def _goal_cell(self) -> GridCell:
        return (
            int(self.get_parameter("goal_x").value),
            int(self.get_parameter("goal_y").value),
        )


def main(args: list[str] | None = None) -> None:
    rclpy.init(args=args)
    node = LunaVXPlannerNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
