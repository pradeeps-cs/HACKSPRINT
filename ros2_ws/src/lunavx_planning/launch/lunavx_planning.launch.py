from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    config = (
        Path(get_package_share_directory("lunavx_planning"))
        / "config"
        / "lunavx_planning.yaml"
    )
    return LaunchDescription(
        [
            Node(
                package="lunavx_planning",
                executable="lunavx_planner_node",
                name="lunavx_planner",
                output="screen",
                parameters=[str(config)],
            )
        ]
    )
