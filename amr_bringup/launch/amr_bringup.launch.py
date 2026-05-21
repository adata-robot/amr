from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo, OpaqueFunction, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def _launch_setup(context, *args, **kwargs):
    robot_model = LaunchConfiguration('robot_model').perform(context)
    use_sim_time = LaunchConfiguration('use_sim_time')
    config_root = Path(LaunchConfiguration('config_root').perform(context)).resolve()

    robot_description_model = f'{robot_model}_simplify'

    config_paths = {
        'rviz_config': config_root / 'rviz' / f'{robot_description_model}.rviz',
        'teleop_config': config_root / 'teleop' / 'f710-teleop-params.yaml',
        'merger_config': config_root / 'lidar' / 'merger.yaml',
        'lidar_config': config_root / 'lidar' / 'lidar.yaml',
        'nav2_params': config_root / 'nav2' / 'nav2_params.yaml',
        'map_file': config_root / 'maps' / 'lab.yaml',
        'keepout_mask': config_root / 'maps' / 'nogo_lab.yaml',
        'realsense_config': config_root / 'camera' / 'rs_camera.yaml',
        'dock_bundle_config': config_root / 'camera' / 'dock_bundle.yaml',
    }

    missing = [str(path) for path in config_paths.values() if not path.exists()]
    if missing:
        raise RuntimeError('External config missing files:\n' + '\n'.join(missing))

    amr_bringup_share = get_package_share_directory('amr_bringup')
    amr_robot_description_share = get_package_share_directory('amr_robot_description')
    ira_laser_tools_share = get_package_share_directory('ira_laser_tools')
    sllidar_share = get_package_share_directory('sllidar_ros2')
    amr_nav2_share = get_package_share_directory('amr_nav2')
    amr_pose_share = get_package_share_directory('amr_pose')
    switch_map_share = get_package_share_directory('switch_map_ros2')
    realsense2_camera_share = get_package_share_directory('realsense2_camera')
    apriltag_ros_share = get_package_share_directory('apriltag_ros')

    return [
        LogInfo(msg=f'[AMR Config] robot_model={robot_model}'),
        LogInfo(msg=f'[AMR Config] config_root={config_root}'),
        LogInfo(msg=f"[AMR Config] nav2_params={config_paths['nav2_params']}"),
        LogInfo(msg=f"[AMR Config] lidar_config={config_paths['lidar_config']}"),
        LogInfo(msg=f"[AMR Config] teleop_config={config_paths['teleop_config']}"),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(amr_robot_description_share) / 'launch' / 'display.launch.py')
            ),
            launch_arguments={
                'config_root': str(config_root),
                'robot_model': robot_description_model,
                'use_sim_time': use_sim_time,
                'rviz_config': f'{robot_description_model}.rviz',
            }.items(),
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(amr_bringup_share) / 'launch' / 'teleop_joy.launch.py')
            ),
            launch_arguments={
                'config_root': str(config_root),
                'use_sim_time': use_sim_time,
                'joy_params_file': str(config_paths['teleop_config']),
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

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(sllidar_share) / 'launch' / 'amr_lidar.launch.py')
            ),
            launch_arguments={
                'config_root': str(config_root),
                'lidar_config_file': str(config_paths['lidar_config']),
                'use_sim_time': use_sim_time,
            }.items(),
        ),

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
            }.items(),
        ),

        TimerAction(
            period=10.0,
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
                'use_sim_time': use_sim_time,
            }.items(),
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(realsense2_camera_share) / 'launch' / 'rs_camera.launch.py')
            ),
            launch_arguments={
                'config_root': str(config_root),
                'config_file': str(config_paths['realsense_config']),
            }.items(),
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(Path(apriltag_ros_share) / 'launch' / 'camera_36h11_bundle.launch.py')
            ),
            launch_arguments={
                'config_root': str(config_root),
                'tag_config_file': str(config_paths['dock_bundle_config']),
            }.items(),
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', str(config_paths['rviz_config'])],
            parameters=[{'use_sim_time': use_sim_time}],
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'robot_model',
            default_value='AMR50',
            description='Base robot model name (e.g. AMR50, AMR100)',
        ),
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation clock if true',
        ),
        DeclareLaunchArgument(
            'config_root',
            default_value=str(Path(__file__).resolve().parents[5] / 'service' / 'config' / 'AMR50'),
            description='External config root path',
        ),
        OpaqueFunction(function=_launch_setup),
    ])
