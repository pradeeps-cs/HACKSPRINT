from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

from pathlib import Path


def generate_launch_description() -> LaunchDescription:
    config = (
        Path(get_package_share_directory("lunavx_ai"))
        / "config"
        / "lunavx_vision.yaml"
    )
    return LaunchDescription(
        [
            Node(
                package="lunavx_ai",
                executable="lunavx_vision_node",
                name="lunavx_vision",
                output="screen",
                parameters=[str(config)],
            )
        ]
    )
