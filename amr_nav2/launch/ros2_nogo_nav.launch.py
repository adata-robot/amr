import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    LogInfo,
    OpaqueFunction,
    TimerAction,
)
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
        default_value='/home/adata/ros2_amr/service/config',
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

    use_composition_arg = DeclareLaunchArgument(
        'use_composition',
        default_value='false',
        description='Run Nav2 nodes in one composable container when true'
    )

    use_respawn_arg = DeclareLaunchArgument(
        'use_respawn',
        default_value='true',
        description='Respawn individual Nav2 processes when they exit'
    )

    # --- Nav2 bringup ---
    def make_nav2_bringup(context):
        params_file = LaunchConfiguration('params_file')
        sim = LaunchConfiguration('use_sim_time').perform(context).strip().lower() in (
            '1', 'true', 'yes', 'on')
        if sim:
            # Simulation only: disable the costmap observation watchdogs (expected_update_rate).
            # Isaac's depth point clouds arrive at ~0.9-1.3 Hz with gaps over 2 s on a loaded host;
            # each gap makes the obstacle layer "not current" and controller_server stops in
            # while(!isCurrent()) -- 1-7 s stalls on every kind of goal (nav bench 2026-10-14 20-set
            # run, set 08). On the robot the cameras run at 15-30 Hz and the watchdog stays as
            # configured in nav2_params.yaml.
            params_file = RewrittenYaml(
                source_file=params_file,
                param_rewrites={'expected_update_rate': '0.0'},
                convert_types=True)
        return IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
            ),
            launch_arguments={
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                # nav2_bringup uses PythonExpression(['not ', slam]); use the
                # Python spelling here so it does not evaluate `not false`.
                'slam': 'False',
                'map': LaunchConfiguration('map'),
                'params_file': params_file,
                'autostart': LaunchConfiguration('autostart'),
                'use_bond': LaunchConfiguration('use_bond'),
                'use_composition': LaunchConfiguration('use_composition'),
                'use_respawn': LaunchConfiguration('use_respawn'),
            }.items(),
        )

    def start_nav2(context):
        nav2_bringup_launch = make_nav2_bringup(context)
        autostart = LaunchConfiguration('autostart').perform(context).strip().lower()
        if autostart in ('0', 'false', 'no', 'off'):
            # ModeManager owns lifecycle activation, so process startup can
            # overlap with keepout startup without activating costmaps early.
            return [
                LogInfo(msg='[Boot] starting Nav2 bringup without fixed delay'),
                nav2_bringup_launch,
            ]

        # Preserve the keepout-first ordering for standalone Nav2 bringup,
        # where nav2_bringup autostarts its lifecycle nodes itself.
        return [TimerAction(
            period=5.0,
            actions=[
                LogInfo(msg='[Boot +5s] keepout phase complete; starting Nav2 bringup'),
                nav2_bringup_launch,
            ],
        )]

    # --- keepout ---
    lifecycle_keepout = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_keepout_zone',
        output='screen',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            # ModeManager explicitly starts and retries this lifecycle manager
            # before activating localization/navigation. This prevents the
            # keepout manager's autostart race from leaving costmaps without
            # a published filter mask.
            'autostart': False,
            'node_names': [
                'keepout_filter_mask_server',
                'costmap_filter_info_server'
            ],
            # Map loading can take several seconds before the lifecycle bond
            # is created, especially on embedded hardware.
            'bond_timeout': 30.0,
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
    ld.add_action(use_composition_arg)
    ld.add_action(use_respawn_arg)

    ld.add_action(lifecycle_keepout)
    ld.add_action(keepout_mask_server)
    ld.add_action(costmap_filter_info_server)
    ld.add_action(OpaqueFunction(function=start_nav2))
    #ld.add_action(rviz_node)

    return ld
