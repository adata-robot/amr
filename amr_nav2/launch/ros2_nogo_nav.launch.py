import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node
from launch.conditions import IfCondition

from nav2_common.launch import RewrittenYaml


def generate_launch_description():

    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    config_root = LaunchConfiguration('config_root')

    # --- Launch Arguments ---
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true'
    )

    config_root_arg = DeclareLaunchArgument(
        'config_root',
        default_value='/home/adata/ros2_amr50/service/config/AMR50',
        description='External config root path'
    )

    map_arg = DeclareLaunchArgument(
        'map',
        default_value=PathJoinSubstitution([config_root, 'maps', 'lab.yaml'])
    )

    params_file_arg = DeclareLaunchArgument(
        'params_file',
        default_value=PathJoinSubstitution([config_root, 'nav2', 'nav2_params.yaml'])
    )

    keepout_mask_arg = DeclareLaunchArgument(
        'keepout_mask',
        default_value=PathJoinSubstitution([config_root, 'maps', 'nogo_lab.yaml'])
    )

    use_rviz_arg = DeclareLaunchArgument(
        'use_rviz',
        default_value='true'
    )

    autostart_arg = DeclareLaunchArgument(
        'autostart',
        default_value='true'
    )

    use_bond_arg = DeclareLaunchArgument(
        'use_bond',
        default_value='true'
    )

    # --- Nav2 bringup ---
    nav2_bringup_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'map': LaunchConfiguration('map'),
            'params_file': LaunchConfiguration('params_file'),
            'autostart': LaunchConfiguration('autostart'),
            'use_bond': LaunchConfiguration('use_bond'),
        }.items(),
    )

    # --- keepout ---
    lifecycle_keepout = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_keepout_zone',
        output='screen',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'autostart': LaunchConfiguration('autostart'),
            'node_names': [
                'keepout_filter_mask_server',
                'costmap_filter_info_server'
            ],
            'bond_timeout': 2.0,
        }],
    )

    keepout_mask_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='keepout_filter_mask_server',
        output='screen',
        respawn=True,
        respawn_delay=1.0,
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'frame_id': 'map',
            'topic_name': '/keepout_filter_mask',
            'yaml_filename': LaunchConfiguration('keepout_mask'),
            'use_bond': LaunchConfiguration('use_bond'),
        }],
    )

    costmap_filter_info_server = Node(
        package='nav2_map_server',
        executable='costmap_filter_info_server',
        name='costmap_filter_info_server',
        output='screen',
        respawn=True,
        respawn_delay=1.0,
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'type': 0,
            'filter_info_topic': '/costmap_filter_info',
            'mask_topic': '/keepout_filter_mask',
            'base': 0.0,
            'multiplier': 1.0,
        }],
    )

    # --- RViz ---
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='log',
        arguments=[
            '-d',
            os.path.join(nav2_bringup_dir, 'rviz', 'nav2_default_view.rviz'),
        ],
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}],
        condition=IfCondition(LaunchConfiguration('use_rviz')),
    )

    ld = LaunchDescription()

    ld.add_action(use_sim_time_arg)
    ld.add_action(config_root_arg)
    ld.add_action(map_arg)
    ld.add_action(params_file_arg)
    ld.add_action(keepout_mask_arg)
    ld.add_action(use_rviz_arg)
    ld.add_action(autostart_arg)
    ld.add_action(use_bond_arg)

    ld.add_action(lifecycle_keepout)
    ld.add_action(nav2_bringup_launch)
    ld.add_action(keepout_mask_server)
    ld.add_action(costmap_filter_info_server)
    #ld.add_action(rviz_node)

    return ld
