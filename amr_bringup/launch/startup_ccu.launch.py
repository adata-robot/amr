import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    # 1. Get the path to the existing launch file package
    # Assumes the launch file is installed to the 'launch' directory of the package
    lc_pkg_share = get_package_share_directory('lower_computer_ccu_ros2')
    
    # 2. Define the launch file to include
    # Corresponds to: ros2 launch lower_computer_ccu_ros2 lc_msg_handler.launch.py
    lc_msg_handler_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(lc_pkg_share, 'launch', 'lc_msg_handler.launch.py')
        )
    )

    # 3. Define the Micro-ROS Agent node
    # Corresponds to: ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0
    micro_ros_agent_node = Node(
        package='micro_ros_agent',
        executable='micro_ros_agent',
        name='micro_ros_agent',
        arguments=['serial', '--dev', '/dev/ttyACM0'],
        respawn=True,
        output='screen'
    )

    # 4. Return the Launch Description
    return LaunchDescription([
        lc_msg_handler_launch,
        micro_ros_agent_node
    ])