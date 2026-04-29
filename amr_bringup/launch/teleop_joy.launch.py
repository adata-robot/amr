import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
# Import the necessary components for launch arguments
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # Find the path to the joystick configuration file
    joy_params = os.path.join(get_package_share_directory('amr_bringup'), 'config', 'f710-teleop-params.yaml')

    # Declare the 'use_sim_time' argument so this file can accept it
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true'
    )

    # Node to launch the joy node
    joy_node = Node(
            package='joy',
            executable='joy_node',
            name='joy_node',
            parameters=[{
                'dev': '/dev/input/js0',
                'deadzone': 0.3,
                'autorepeat_rate': 20.0,
            },
            # Apply the 'use_sim_time' parameter from the argument
            {'use_sim_time': LaunchConfiguration('use_sim_time')}],
         )

    # Node to launch the teleop_twist_joy node
    teleop_node = Node(
        package='teleop_twist_joy',
        executable='teleop_node',
        name='teleop_node',
        # Apply the 'use_sim_time' parameter from the argument
        parameters=[joy_params, {'use_sim_time': LaunchConfiguration('use_sim_time')}],
        remappings=[('/cmd_vel', '/cmd_vel')]
    )

    # Return all the components to be launched
    return LaunchDescription([
        use_sim_time_arg,
        joy_node,
        teleop_node
    ])