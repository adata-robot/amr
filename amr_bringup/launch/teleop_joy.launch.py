from launch import LaunchDescription
from launch_ros.actions import Node
# Import the necessary components for launch arguments
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution

def generate_launch_description():
    config_root = LaunchConfiguration('config_root')
    default_joy_params = PathJoinSubstitution([
        config_root,
        'teleop',
        'f710-teleop-params.yaml'
    ])

    # Declare the 'use_sim_time' argument so this file can accept it
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true'
    )

    config_root_arg = DeclareLaunchArgument(
        'config_root',
        default_value='/home/adata/ros2_amr50/service/config/AMR50',
        description='External config root path'
    )

    joy_params_arg = DeclareLaunchArgument(
        'joy_params_file',
        default_value=default_joy_params,
        description='Path to teleop_twist_joy parameter yaml'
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
        parameters=[
            LaunchConfiguration('joy_params_file'),
            {'use_sim_time': LaunchConfiguration('use_sim_time')}
        ],
        remappings=[('/cmd_vel', '/cmd_vel_joy')]
    )

    # Return all the components to be launched
    return LaunchDescription([
        use_sim_time_arg,
        config_root_arg,
        joy_params_arg,
        joy_node,
        teleop_node
    ])
