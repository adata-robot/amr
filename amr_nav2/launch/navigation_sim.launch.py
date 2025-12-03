import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, SetEnvironmentVariable, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterFile
from nav2_common.launch import RewrittenYaml

def generate_launch_description():
    """
    Purpose:
    This launch file is responsible for configuring and launching the ROS 2 Navigation Stack (Nav2).
    It sets up all necessary components for localization (AMCL), mapping (Map Server), planning,
    and control, allowing the robot to navigate autonomously using a pre-existing map.

    Usage & Parameters:
    This file is typically included by a top-level launch file which passes these parameters.

    - `use_sim_time` (bool, default: 'true'):
      Must be true when using a simulation like Gazebo.

    - `autostart` (bool, default: 'true'):
      Automatically starts and activates the Nav2 lifecycle nodes upon launch.

    - `params_file` (string):
      Full path to your custom `nav2_params.yaml` file. This is the most important
      configuration file, as it defines the behavior of the entire Nav2 stack.

    - `map_yaml_file` (string):
      Full path to the map's .yaml file, which is loaded by the Map Server.

    - `default_bt_xml_filepath` (string):
      Specifies the Behavior Tree XML file that dictates the high-level navigation logic.

    - `use_rviz` (bool, default: 'false'):
      A flag to control whether RViz2 is launched by this file.

    Execution Flow:
    1.  **Environment Setup**: Sets ROS 2 logging and middleware (RMW) environment variables.
    2.  **Include Official Nav2 Bringup**: The `nav2_launch_cmd` includes the standard `bringup_launch.py`
        from the `nav2_bringup` package. This is the modern, recommended way to start the full stack.
    3.  **Manual Node Definition**: The `nav2_bringup_cmd` GroupAction manually defines several Nav2
        nodes (Map Server, AMCL, etc.). NOTE: Launching these manually AND including the official
        bringup can lead to conflicts.
    4.  **Helper Node Launch**: Starts a custom `initial_pose_publisher` node.
    5.  **Static Transform**: Publishes a static transform from `map` to `odom`. NOTE: This is
        generally incorrect as this transform should be dynamically published by a localization
        system like AMCL.
    6.  **Visualization**: Optionally launches RViz2 with a default Nav2 configuration.
    """
    # === 1. Package and File Path Setup ===
    amr_bringup_dir = get_package_share_directory('amr_bringup')
    amr_navigation_dir = get_package_share_directory('amr_nav2')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    # === 2. Launch Argument Configuration ===
    namespace = LaunchConfiguration('namespace')
    use_sim_time = LaunchConfiguration('use_sim_time')
    autostart = LaunchConfiguration('autostart')
    params_file = LaunchConfiguration('params_file')
    default_bt_xml_filepath = LaunchConfiguration('default_bt_xml_filepath')
    map_yaml_file = LaunchConfiguration('map_yaml_file')
    use_rviz = LaunchConfiguration('use_rviz')

    # Define default paths for parameters and map
    default_params_file = os.path.join(amr_bringup_dir, 'config', 'nav2_params.yaml')
    default_map_yaml_file = os.path.join(amr_navigation_dir, 'maps', 'hospital.yaml')
    default_bt_xml_path = os.path.join(
        nav2_bringup_dir,
        'behavior_trees',
        'navigate_w_replanning_and_recovery.xml'
    )

    # === 3. Define Core Launch Actions ===

    # Action to include the official Nav2 launch file. This is the preferred method.
    nav2_launch_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'autostart': autostart,
            'map': map_yaml_file,
            'params_file': params_file
        }.items()
    )

    # GroupAction for manually launching Nav2 components.
    # WARNING: This conflicts with the `nav2_launch_cmd` above.
    # It's kept here to document the original file's structure.
    manual_nav2_cmd_group = GroupAction(
        [
            SetEnvironmentVariable('RCUTILS_LOGGING_BUFFERED_STREAM', '1'),
            Node(
                package='nav2_map_server',
                executable='map_server',
                name='map_server',
                output='screen',
                parameters=[{'use_sim_time': use_sim_time},
                            {'yaml_filename': map_yaml_file}],
            ),
            Node(
                package='nav2_amcl',
                executable='amcl',
                name='amcl',
                output='screen',
                parameters=[params_file],
            ),
            # Other nodes like controller_server, planner_server were commented out...
        ]
    )

    # A custom node to publish the robot's initial pose.
    initial_pose_cmd = Node(
        package='amr_pose',
        executable='initial_pose_publisher',
        name='initial_pose_publisher',
        output='screen'
    )

    # Static transform publisher.
    # WARNING: This is incorrect for a dynamic system. AMCL should provide this transform.
    static_tf_publisher_cmd = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='map_to_odom_static_broadcaster',
        output='screen',
        arguments=['0', '0', '0', '0', '0', '0', 'map', 'odom'],
        parameters=[{'use_sim_time': use_sim_time}]
    )

    # RViz2 visualization node.
    rviz_cmd = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', os.path.join(nav2_bringup_dir, 'rviz', 'nav2_default_view.rviz')],
        parameters=[{'use_sim_time': use_sim_time}]
    )

    # === 4. Assemble the Launch Description ===
    ld = LaunchDescription()

    # Declare Launch Arguments
    ld.add_action(DeclareLaunchArgument('namespace', default_value=''))
    ld.add_action(DeclareLaunchArgument('use_sim_time', default_value='true'))
    ld.add_action(DeclareLaunchArgument('autostart', default_value='true'))
    ld.add_action(DeclareLaunchArgument('params_file', default_value=default_params_file))
    ld.add_action(DeclareLaunchArgument('default_bt_xml_filepath', default_value=default_bt_xml_path))
    ld.add_action(DeclareLaunchArgument('map_yaml_file', default_value=default_map_yaml_file))
    ld.add_action(DeclareLaunchArgument('use_rviz', default_value='false'))

    # Add actions to the launch description
    ld.add_action(nav2_launch_cmd)
    # The following actions from the original file are problematic and should be removed.
    # ld.add_action(manual_nav2_cmd_group)
    # ld.add_action(static_tf_publisher_cmd)
    ld.add_action(initial_pose_cmd)
    ld.add_action(rviz_cmd)

    return ld