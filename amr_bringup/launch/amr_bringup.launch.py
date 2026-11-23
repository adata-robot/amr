from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo, OpaqueFunction, TimerAction
from launch.launch_description_sources import AnyLaunchDescriptionSource, PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import LifecycleNode, Node


def _find_repo_root(start: Path) -> Path:
    for parent in [start] + list(start.parents):
        if (parent / 'ros2_ws' / 'src').exists() and (parent / 'config').exists():
            return parent
    return start


def _find_slam_launch(repo_root: Path) -> Path:
    src_launch = repo_root / 'ros2_ws' / 'src' / 'slam_toolbox' / 'launch' / 'online_async_launch.py'
    if src_launch.exists():
        return src_launch
    slam_toolbox_share = get_package_share_directory('slam_toolbox')
    return Path(slam_toolbox_share) / 'launch' / 'online_async_launch.py'


def _as_bool(value: str) -> bool:
    return str(value).strip().lower() in ('1', 'true', 'yes', 'on')


def _spray_module_actions(use_sim_time):
    # 噴霧（消毒）模組：disinfect_module_control 經 Modbus TCP 跟模組上的 PLC 溝通。
    share = get_package_share_directory('disinfect_module_control_ros2')
    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(share) / 'launch' / 'disinfect_module_control.launch.py')
            ),
        ),
    ]


# AMR 上層疊加的裝置（upper_module 參數）-> 要額外啟動的 launch actions。
# 加新的上層模組：寫一個 _xxx_module_actions(use_sim_time)，在這裡登記名稱。
UPPER_MODULES = {
    'none': lambda use_sim_time: [],
    'spray': _spray_module_actions,
}


def _launch_setup(context, *args, **kwargs):
    robot_model = LaunchConfiguration('robot_model').perform(context)
    operation_mode = LaunchConfiguration('operation_mode').perform(context).strip().lower()
    enable_mode_manager = _as_bool(LaunchConfiguration('enable_mode_manager').perform(context))
    launch_mode_manager = _as_bool(LaunchConfiguration('launch_mode_manager').perform(context))
    initial_mode = LaunchConfiguration('initial_mode')
    mode_manager_startup_delay = LaunchConfiguration('mode_manager_startup_delay')
    use_sim_time = LaunchConfiguration('use_sim_time')
    use_sim_time_value = LaunchConfiguration('use_sim_time').perform(context)
    # use_sim_time 同時決定「模擬 / 實機」：true = Isaac Sim（沒有實體硬體，感測器由
    # Isaac 發佈），false = 實機。config/startup.sh 用同一個參數決定 CCU 與 domain。
    # 實機回放 bag 也是 use_sim_time=true，那時同樣不需要硬體驅動，兩者一致。
    sim = _as_bool(use_sim_time_value)
    config_root = Path(LaunchConfiguration('config_root').perform(context)).resolve()
    repo_root = _find_repo_root(Path(__file__).resolve())
    lidar_normal = _as_bool(LaunchConfiguration('lidar_normal').perform(context))

    enable_recorder = _as_bool(LaunchConfiguration('enable_recorder').perform(context))

    enable_camera_avoidance = _as_bool(
        LaunchConfiguration('enable_camera_avoidance').perform(context))
    camera_avoidance_front = LaunchConfiguration('camera_avoidance_front')
    camera_avoidance_rear = LaunchConfiguration('camera_avoidance_rear')
    camera_avoidance_laserscan = LaunchConfiguration('camera_avoidance_laserscan')

    upper_module = LaunchConfiguration('upper_module').perform(context).strip().lower() or 'none'
    if upper_module not in UPPER_MODULES:
        raise RuntimeError(
            f"Invalid upper_module '{upper_module}'. "
            f"Use one of: {', '.join(UPPER_MODULES)}."
        )

    if operation_mode not in ('navigation', 'mapping'):
        raise RuntimeError(
            f"Invalid operation_mode '{operation_mode}'. Use 'navigation' or 'mapping'."
        )

    variant_suffix = '' if lidar_normal else '_beta'
    robot_description_model = f'{robot_model}{variant_suffix}_simplify'

    config_paths = {
        'rviz_config': config_root / 'rviz' / 'default.rviz',
        'rviz_mapping_config': config_root / 'rviz' / 'mapping.rviz',
        'teleop_config': config_root / 'teleop' / 'f710-teleop-params.yaml',
        'merger_config': config_root / 'lidar' / 'merger.yaml',
        'lidar_config': config_root / 'lidar' / 'lidar.yaml',
        'nav2_params': config_root / 'nav2' / 'nav2_params.yaml',
        'slam_params': config_root / 'slam' / 'slam_params.yaml',
        'map_file': config_root / 'maps' / 'default.yaml',
        'keepout_mask': config_root / 'maps' / 'default_nogo.yaml',
        'realsense_config': config_root / 'camera' / 'rs_camera.yaml',
        'camera_avoidance_config': config_root / 'camera' / 'camera_avoidance.yaml',
        'dock_bundle_config': config_root / 'camera' / 'dock_bundle.yaml',
    }

    slam_params_path = config_paths['slam_params']
    if not slam_params_path.exists():
        slam_params_path = repo_root / 'ros2_ws' / 'src' / 'slam_toolbox' / 'config' / 'mapper_params_online_async.yaml'
    # 模擬專用的 SLAM 覆蓋檔：只寫跟實機不同的參數，疊在 slam_params.yaml 之後。
    sim_slam_overlay = config_root / 'sim' / 'slam_params.yaml'
    slam_param_files = [str(slam_params_path)]
    if sim and sim_slam_overlay.exists():
        slam_param_files.append(str(sim_slam_overlay))

    skip_check = {'slam_params'}
    if not enable_camera_avoidance:
        skip_check.add('camera_avoidance_config')

    missing = [
        str(path) for key, path in config_paths.items()
        if key not in skip_check and not path.exists()
    ]
    if missing:
        raise RuntimeError('External config missing files:\n' + '\n'.join(missing))

    amr_bringup_share = get_package_share_directory('amr_bringup')
    amr_tools_share = get_package_share_directory('amr_tools')
    amr_robot_description_share = get_package_share_directory('amr_robot_description')
    ira_laser_tools_share = get_package_share_directory('ira_laser_tools')
    sllidar_share = get_package_share_directory('sllidar_ros2')
    amr_nav2_share = get_package_share_directory('amr_nav2')
    amr_pose_share = get_package_share_directory('amr_pose')
    switch_map_share = get_package_share_directory('switch_map_ros2')
    realsense2_camera_share = get_package_share_directory('realsense2_camera')
    camera_avoidance_share = get_package_share_directory('camera_avoidance')
    apriltag_ros_share = get_package_share_directory('apriltag_ros')
    rosbridge_server_share = get_package_share_directory('rosbridge_server')
    system_control_share = get_package_share_directory('system_control_ros2')
    slam_launch_path = _find_slam_launch(repo_root)

    if enable_mode_manager:
        should_launch_nav2 = True
        should_launch_slam = False
        # The mode manager owns lifecycle transitions when enabled.  Disable
        # Nav2 autostart to avoid concurrent RESUME/STARTUP requests.
        nav2_autostart = 'false'
    else:
        should_launch_nav2 = operation_mode == 'navigation'
        should_launch_slam = operation_mode == 'mapping'
        nav2_autostart = 'true'

    actions = [
        LogInfo(msg=f'[AMR Config] robot_model={robot_model}'),
        LogInfo(msg=f'[AMR Config] lidar_normal={lidar_normal}'),
        LogInfo(msg=f'[AMR Config] operation_mode={operation_mode}'),
        LogInfo(msg=f'[AMR Config] config_root={config_root}'),
        LogInfo(msg=f"[AMR Config] nav2_params={config_paths['nav2_params']}"),
        LogInfo(msg=f"[AMR Config] lidar_config={config_paths['lidar_config']}"),
        LogInfo(msg=f"[AMR Config] teleop_config={config_paths['teleop_config']}"),
        LogInfo(msg=f'[AMR Config] slam_launch={slam_launch_path}'),
        LogInfo(msg=f'[AMR Config] enable_mode_manager={enable_mode_manager}'),
        LogInfo(msg=f'[AMR Config] launch_mode_manager={launch_mode_manager}'),
        LogInfo(msg=f'[AMR Config] enable_camera_avoidance={enable_camera_avoidance}'),
        LogInfo(msg=f'[AMR Config] enable_recorder={enable_recorder}'),
        LogInfo(msg=f'[AMR Config] upper_module={upper_module}'),
        LogInfo(msg=f"[AMR Config] mode={'SIM (use_sim_time=true: no hardware drivers)' if sim else 'ROBOT'}"),
        LogInfo(msg=f"[AMR Config] slam_params={', '.join(slam_param_files)}"),
    ]

    actions.extend([
        # Keep the map saver independent from Nav2 navigation/localization
        # lifecycle transitions. This keeps /map_saver/save_map available in
        # mapping mode for SystemController.
        Node(
            package='nav2_map_server',
            executable='map_saver_server',
            name='map_saver',
            output='screen',
            parameters=[
                str(config_paths['nav2_params']),
                {
                    'use_sim_time': use_sim_time,
                    'save_map_timeout': 30.0,
                    'free_thresh_default': 0.10,
                    'occupied_thresh_default': 0.65,
                    'map_subscribe_transient_local': True,
                },
            ],
        ),
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_map_saver',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'autostart': True,
                'node_names': ['map_saver'],
                # Bond formation competes with heavy DDS discovery at bringup
                # (lidar, cameras, nav2, slam all start together). The default
                # 4s timeout expires before map_saver's bond is discovered,
                # aborting the bringup. Match lifecycle_manager_slam's 30s.
                'bond_timeout': 30.0,
            }],
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(amr_robot_description_share) / 'launch' / 'display.launch.py')
            ),
            launch_arguments={
                'config_root': str(config_root),
                'robot_model': robot_description_model,
                'use_sim_time': use_sim_time,
                'rviz_config': 'default.rviz',
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(amr_tools_share) / 'launch' / 'teleop_joy.launch.py')
            ),
            launch_arguments={
                'config_root': str(config_root),
                'use_sim_time': use_sim_time,
                'joy_params_file': str(config_paths['teleop_config']),
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(amr_tools_share) / 'launch' / 'turn_signal.launch.py')
            ),
            launch_arguments={
                'look_ahead_distance': '2.0',
                'turn_threshold_deg': '10.0',
                'hold_duration_sec': '2.0',
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(amr_tools_share) / 'launch' / 'velocity_priority.launch.py')
            ),
            launch_arguments={
                'robot_model': robot_model,
                # 模擬沒有超音波陣列，/ultrasound_1..8 不會有人發，emergency_check 會把
                # 所有方向都判成撞牆、/cmd_vel 一律歸零。只有實機開閘控。
                'ultrasound_on': 'False' if sim else 'True',
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(ira_laser_tools_share) / 'launch' / 'laserscan_multi_merger_custom.launch.py')
            ),
            launch_arguments={
                'config_root': str(config_root),
                'config_file': str(config_paths['merger_config']),
                'use_sim_time': use_sim_time,
            }.items(),
        ),
        # 實體 RPLIDAR 驅動只在實機跑；模擬時 /front_scan_ori、/rear_scan_ori 由 Isaac
        # （經 sim_tools 的 scan relay）發佈，frame 與本驅動一致。
        *([] if sim else [IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(sllidar_share) / 'launch' / 'amr_lidar.launch.py')
            ),
            launch_arguments={
                'config_root': str(config_root),
                'lidar_config_file': str(config_paths['lidar_config']),
                'use_sim_time': use_sim_time,
            }.items(),
        )]),
        TimerAction(
            period=3.0,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        str(Path(amr_pose_share) / 'launch' / 'amr_pose.launch.py')
                    ),
                    launch_arguments={
                        'use_sim_time': use_sim_time,
                    }.items(),
                ),
            ]
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(switch_map_share) / 'launch' / 'switch_map.launch.py')
            ),
            launch_arguments={
                'config_root': str(config_root),
                'map_path': str(config_root / 'maps'),
                'use_sim_time': use_sim_time,
            }.items(),
        ),
        # These nodes initialize USB cameras and image-processing pipelines.
        # Start them after lifecycle service discovery so they do not delay
        # keepout/map_server/controller_server get_state services at boot.
        # RealSense 驅動只在實機跑（模擬的相機影像由 Isaac 發佈，topic 與 frame 相同）；
        # AprilTag 偵測兩種模式都跑，dock_ros2 靠它的 dock_bundle TF。
        TimerAction(
            period=15.0,
            actions=[
                *([] if sim else [IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        str(Path(realsense2_camera_share) / 'launch' / 'rs_camera.launch.py')
                    ),
                    launch_arguments={
                        'config_root': str(config_root),
                        'config_file': str(config_paths['realsense_config']),
                    }.items(),
                )]),
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        str(Path(apriltag_ros_share) / 'launch' / 'camera_36h11_bundle.launch.py')
                    ),
                    launch_arguments={
                        'config_root': str(config_root),
                        'tag_config_file': str(config_paths['dock_bundle_config']),
                    }.items(),
                ),
            ],
        ),
        IncludeLaunchDescription(
            AnyLaunchDescriptionSource(
                str(Path(rosbridge_server_share) / 'launch' / 'rosbridge_websocket_launch.xml')
            ),
            launch_arguments={
                'use_sim_time': use_sim_time,
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(system_control_share) / 'launch' / 'system_controller.launch.py')
            ),
            launch_arguments={
                'map_path': str(config_root / 'maps'),
                'use_sim_time': use_sim_time,
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(system_control_share) / 'launch' / 'api_controller.launch.py')
            ),
            launch_arguments={
                'use_sim_time': use_sim_time,
            }.items(),
        ),
    ])

    # Camera obstacle avoidance: depth point cloud -> filtered PointCloud2 for
    # the nav2 costmap VoxelLayer. Must start after the RealSense driver (15s)
    # so that base_link -> camera optical frame TF is already available;
    # otherwise project_cloud only logs TF lookup warnings.
    # Runtime on/off is also available via /camera_avoidance_enable (Bool).
    if enable_camera_avoidance:
        actions.append(
            TimerAction(
                period=20.0,
                actions=[
                    IncludeLaunchDescription(
                        PythonLaunchDescriptionSource(
                            str(Path(camera_avoidance_share) / 'launch' / 'camera_avoidance.launch.py')
                        ),
                        launch_arguments={
                            'params_file': str(config_paths['camera_avoidance_config']),
                            'use_sim_time': use_sim_time,
                            'enable_front': camera_avoidance_front,
                            'enable_rear': camera_avoidance_rear,
                            # filtered_pcl -> pointcloud_to_laserscan -> /front_camera_scan、/rear_camera_scan，
                            # nav2 camera_layer 吃 LaserScan。
                            'use_laserscan': camera_avoidance_laserscan,
                        }.items(),
                    ),
                ],
            )
        )
    else:
        actions.append(LogInfo(msg='[AMR Config] camera_avoidance bringup is disabled'))

    # Per-task bag recording: disinfect_mgr_ros2 sends start:<tag> / stop:<reason> on
    # /recorder, and only while someone subscribes there. The recorder stays idle until
    # then, so it needs no startup delay; camera_relay waits for the cameras on its own.
    # Bag location, size limits and respawn live in recorder's own launch file.
    if enable_recorder:
        recorder_share = get_package_share_directory('recorder')
        actions.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    str(Path(recorder_share) / 'launch' / 'rosbag_recorder.launch.py')
                ),
            )
        )
    else:
        actions.append(LogInfo(msg='[AMR Config] recorder bringup is disabled'))

    actions.extend(UPPER_MODULES[upper_module](use_sim_time))

    if not enable_mode_manager:
        actions.append(
            Node(
                package='rviz2',
                executable='rviz2',
                name='rviz2',
                output='screen',
                arguments=['-d', str(config_paths['rviz_config'])],
                parameters=[{'use_sim_time': use_sim_time}],
            )
        )
    else:
        actions.append(LogInfo(msg='[AMR Mode] RViz is managed by mode_manager service'))

    if should_launch_nav2:
        actions.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    str(Path(amr_nav2_share) / 'launch' / 'ros2_nogo_nav.launch.py')
                ),
                launch_arguments={
                    'config_root': str(config_root),
                    'use_sim_time': use_sim_time,
                    'params_file': str(config_paths['nav2_params']),
                    'map': str(config_paths['map_file']),
                    'keepout_mask': str(config_paths['keepout_mask']),
                    'autostart': nav2_autostart,
                    'use_composition': LaunchConfiguration('use_composition'),
                    'use_respawn': LaunchConfiguration('use_respawn'),
                }.items(),
            )
        )
    else:
        actions.append(LogInfo(msg='[AMR Mode] mapping: Nav2/AMCL bringup is disabled'))

    if enable_mode_manager:
        actions.extend([
            LifecycleNode(
                package='slam_toolbox',
                executable='async_slam_toolbox_node',
                name='slam_toolbox',
                namespace='',
                output='screen',
                parameters=[
                    *slam_param_files,
                    {
                        'use_lifecycle_manager': True,
                        'use_sim_time': use_sim_time,
                    },
                ],
                remappings=[
                    ('/map', '/slam_map'),
                    ('map', 'slam_map'),
                ],
            ),
            Node(
                package='nav2_lifecycle_manager',
                executable='lifecycle_manager',
                name='lifecycle_manager_slam',
                output='screen',
                parameters=[{
                    'use_sim_time': use_sim_time,
                    'autostart': False,
                    'node_names': ['slam_toolbox'],
                    'bond_timeout': 30.0,
                }],
            ),
        ])
        actions.append(LogInfo(msg='[AMR Mode] persistent SLAM LifecycleNode managed by lifecycle_manager_slam'))
    elif should_launch_slam:
        actions.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(str(slam_launch_path)),
                launch_arguments={
                    'autostart': 'true',
                    'use_lifecycle_manager': 'false',
                    'use_sim_time': use_sim_time,
                    'slam_params_file': str(slam_params_path),
                }.items(),
            )
        )
    else:
        if enable_mode_manager:
            actions.append(LogInfo(msg='[AMR Mode] SLAM launch is managed by mode_manager service'))
        else:
            actions.append(LogInfo(msg='[AMR Mode] navigation: SLAM toolbox bringup is disabled'))

    if enable_mode_manager and launch_mode_manager:
        actions.append(
            Node(
                package='system_control_ros2',
                executable='mode_manager',
                name='amr_mode_manager',
                output='screen',
                parameters=[{
                    'initial_mode': initial_mode,
                    'apply_initial_mode': True,
                    'startup_delay_sec': mode_manager_startup_delay,
                    # Keepout startup can take longer than 15 seconds while
                    # both RealSense devices are initializing. The lifecycle
                    # service remains busy until all managed nodes are active.
                    'service_timeout_sec': 30.0,
                    'nav_manager_wait_timeout_sec': 45.0,
                    'keepout_manager_active_service':
                        '/lifecycle_manager_keepout_zone/is_active',
                    'keepout_manager_manage_service':
                        '/lifecycle_manager_keepout_zone/manage_nodes',
                    'nav_ready_timeout_sec': 90.0,
                    'pause_confirm_timeout_sec': 15.0,
                    'slam_map_wait_timeout_sec': 60.0,
                    'nav_manager_services': [
                        '/lifecycle_manager_localization/manage_nodes',
                        '/lifecycle_manager_navigation/manage_nodes',
                    ],
                    'set_mode_service': '/amr_mode/set_mode',
                    'get_mode_service': '/amr_mode/get_mode',
                    'enable_rviz_mode_switch': True,
                    'rviz_navigation_config': str(config_paths['rviz_config']),
                    'rviz_mapping_config': str(config_paths['rviz_mapping_config']),
                    'rviz_ready_timeout_sec': 30.0,
                    'rviz_mode_display_service': '/rviz2/set_mode_display',
                    # Start RViz after lifecycle readiness. OpenGL and RViz
                    # subscriptions otherwise compete with DDS discovery.
                    'rviz_start_early': False,
                    'slam_manager_service':
                        '/lifecycle_manager_slam/manage_nodes',
                }],
            )
        )
    elif enable_mode_manager:
        actions.append(
            LogInfo(
                msg='[AMR Mode] mode_manager process launch disabled; '
                    'start system_control_ros2 mode_manager.launch.py manually'
            )
        )

    return actions


def generate_launch_description():
    repo_root = _find_repo_root(Path(__file__).resolve())
    return LaunchDescription([
        DeclareLaunchArgument(
            'robot_model',
            default_value='AMR50',
            description='Base robot model name (e.g. AMR50, AMR100)',
        ),
        DeclareLaunchArgument(
            'lidar_normal',
            default_value='true',
            description=(
                'true: normal lidar mount (AMR50_simplify.urdf.xacro). '
                'false: upside-down lidar mount (AMR50_beta_simplify.urdf.xacro).'
            ),
        ),
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation clock if true',
        ),
        DeclareLaunchArgument(
            'operation_mode',
            default_value='navigation',
            description="Bringup mode: 'navigation' or 'mapping'",
        ),
        DeclareLaunchArgument(
            'enable_mode_manager',
            default_value='true',
            description='Run both SLAM and Nav2 and switch with /amr_mode/set_mode service',
        ),
        DeclareLaunchArgument(
            'launch_mode_manager',
            default_value='true',
            description='Launch ModeManager in this bringup; set false for standalone debugging',
        ),
        DeclareLaunchArgument(
            'initial_mode',
            default_value='nav',
            description="Initial mode for mode manager: 'nav' or 'map'",
        ),
        DeclareLaunchArgument(
            'mode_manager_startup_delay',
            default_value='2.0',
            description='Seconds to wait before mode manager applies initial mode',
        ),
        DeclareLaunchArgument(
            'use_composition',
            default_value='false',
            description='Run Nav2 nodes in one composable container when true',
        ),
        DeclareLaunchArgument(
            'use_respawn',
            default_value='true',
            description='Respawn individual Nav2 processes when they exit',
        ),
        DeclareLaunchArgument(
            'enable_camera_avoidance',
            default_value='true',
            description='Launch camera point cloud filtering for costmap obstacle avoidance',
        ),
        DeclareLaunchArgument(
            'camera_avoidance_front',
            default_value='true',
            description='Enable front camera point cloud filtering',
        ),
        DeclareLaunchArgument(
            'camera_avoidance_rear',
            default_value='false',
            description=(
                'Enable rear camera point cloud filtering. '
                'Requires pointcloud__neon_.enable: true on the rear camera.'
            ),
        ),
        DeclareLaunchArgument(
            'camera_avoidance_laserscan',
            default_value='true',
            description=(
                'Convert filtered camera point clouds to LaserScan '
                '(/front_camera_scan, /rear_camera_scan) for the nav2 camera_layer'
            ),
        ),
        DeclareLaunchArgument(
            'enable_recorder',
            default_value='true',
            description='Launch the recorder (rosbag_recorder + camera_relay) for per-task bags',
        ),
        DeclareLaunchArgument(
            'upper_module',
            default_value='none',
            description=(
                "Device stacked on top of the AMR; selects the extra nodes to launch. "
                "'none': base only. 'spray': spray (disinfection) module, "
                "launches disinfect_module_control."
            ),
        ),
        DeclareLaunchArgument(
            'config_root',
            default_value=str(repo_root / 'config'),
            description='External config root path',
        ),
        OpaqueFunction(function=_launch_setup),
    ])