import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
# NEW: Import the IfCondition tool
from launch.conditions import IfCondition

def generate_launch_description():
    """
    This launch file is dedicated to launching the Nav2 stack.
    It assumes the robot simulation and sensor processing are already running.
    It also includes an option to launch RViz for visualization.
    """
    amr_nav2_dir = get_package_share_directory('amr_nav2')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    # --- Declare Launch Arguments ---
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )
    map_arg = DeclareLaunchArgument(
        'map',
        default_value=os.path.join(amr_nav2_dir, 'maps', 'hospital_map_final.yaml'),
        description='Full path to the map file to load'
    )
    # hospital_map_final
    params_file_arg = DeclareLaunchArgument(
        'params_file',
        default_value=os.path.join(amr_nav2_dir, 'config', 'nav2_params_clean.yaml'),
        description='Full path to the Nav2 parameters file'
    )
    # NEW: Declare the argument for using RViz
    use_rviz_arg = DeclareLaunchArgument(
        'use_rviz',
        default_value='true',
        description='Whether to start RViz'
    )

    # --- Define Core Actions ---

    # Include the official Nav2 bringup launch file
    nav2_bringup_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'map': LaunchConfiguration('map'),
            'params_file': LaunchConfiguration('params_file'),
            'autostart': 'true'
        }.items()
    )

    # NEW: Define the RViz node with a condition
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='log',
        arguments=['-d', os.path.join(nav2_bringup_dir, 'rviz', 'nav2_default_view.rviz')],
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}],
        # This node will only be launched if 'use_rviz' is true
        condition=IfCondition(LaunchConfiguration('use_rviz'))
    )
    
    # --- Assemble Launch Description ---
    ld = LaunchDescription()
    
    ld.add_action(use_sim_time_arg)
    ld.add_action(map_arg)
    ld.add_action(params_file_arg)
    ld.add_action(use_rviz_arg) # NEW: Add the rviz argument to the launch description
    
    ld.add_action(nav2_bringup_launch)
    ld.add_action(rviz_node) # NEW: Add the conditional rviz node
    
    return ld