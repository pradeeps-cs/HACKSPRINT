from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    config = (
        Path(get_package_share_directory("lunavx_safety"))
        / "config"
        / "lunavx_safety.yaml"
    )
    return LaunchDescription(
        [
            Node(
                package="lunavx_safety",
                executable="lunavx_safety_node",
                name="lunavx_safety",
                output="screen",
                parameters=[str(config)],
            )
        ]
    )
