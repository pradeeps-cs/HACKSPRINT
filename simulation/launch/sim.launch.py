import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Resolve paths relative to simulation/launch/sim.launch.py
    launch_dir = os.path.dirname(os.path.abspath(__file__))
    sim_dir = os.path.dirname(launch_dir)
    default_world = os.path.join(sim_dir, 'worlds', 'lunar_south_pole.sdf')

    use_sim_time = LaunchConfiguration('use_sim_time')
    world_file = LaunchConfiguration('world')

    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )

    declare_world = DeclareLaunchArgument(
        'world',
        default_value=default_world,
        description='Full path to the lunar SDF world file'
    )

    # Launch Gazebo Sim (Harmonic / Fortress) with the lunar south pole world
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': ['-r ', world_file]
        }.items()
    )

    # Bridge Gazebo topics to ROS 2 for Nav2, SLAM, and EKF sensor fusion
    gz_ros_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='lunanav_gz_bridge',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/imu@sensor_msgs/msg/Imu[gz.msgs.IMU',
            '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
            '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
        ]
    )

    # NOTE: Once you add a rover URDF in simulation/models/lunanav_rover.urdf,
    # uncomment robot_state_publisher and ros_gz_sim 'create' node here to spawn it.

    return LaunchDescription([
        declare_use_sim_time,
        declare_world,
        gz_sim,
        gz_ros_bridge,
    ])