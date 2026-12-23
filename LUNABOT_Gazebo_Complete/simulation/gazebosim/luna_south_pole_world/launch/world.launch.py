"""ROS 2 launcher for the environment; optionally bridge simulated time."""
from pathlib import Path
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def setup(context):
    share=Path(get_package_share_directory('luna_south_pole_world'))
    mode=LaunchConfiguration('mode').perform(context)
    if mode not in ('low_sun','dark'):
        raise ValueError('mode must be low_sun or dark')
    world=share/'worlds'/('luna_south_pole_dark.sdf' if mode=='dark' else 'luna_south_pole.sdf')
    resource=str(share/'models')+(':'+os.environ['GZ_SIM_RESOURCE_PATH'] if os.environ.get('GZ_SIM_RESOURCE_PATH') else '')
    cmd=['gz','sim','-r']
    if LaunchConfiguration('headless').perform(context).lower() in ('true','1'):
        cmd += ['-s','--headless-rendering']
    actions=[ExecuteProcess(cmd=cmd+[str(world)],output='screen',additional_env={'GZ_SIM_RESOURCE_PATH':resource})]
    if LaunchConfiguration('bridge_clock').perform(context).lower() in ('true','1'):
        actions.append(Node(package='ros_gz_bridge',executable='parameter_bridge',arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],output='screen'))
    return actions

def generate_launch_description():
    return LaunchDescription([DeclareLaunchArgument('mode',default_value='low_sun'),DeclareLaunchArgument('headless',default_value='false'),DeclareLaunchArgument('bridge_clock',default_value='true'),OpaqueFunction(function=setup)])
