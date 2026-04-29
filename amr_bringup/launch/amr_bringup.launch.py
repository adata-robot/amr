import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    
    # ==========================================
    # 1. Configuration & Paths
    # ==========================================
    
    robot_model = LaunchConfiguration('robot_name', default='AMR500_simplify')

    # Paths to packages (using FindPackageShare for lazy loading where possible)
    amr_bringup_pkg = FindPackageShare('amr_bringup')
    ira_laser_tools_pkg = FindPackageShare('ira_laser_tools')
    amr_robot_description_pkg = FindPackageShare('amr_robot_description')
    sllidar_ros2_pkg = FindPackageShare('sllidar_ros2')
    amr_nav2_pkg = FindPackageShare('amr_nav2')
    amr_pose_pkg = FindPackageShare('amr_pose')
    switch_map_pkg = FindPackageShare('switch_map_ros2')

    # We need the string path for RViz path construction as per the original file
    amr_bringup_path_str = get_package_share_directory('amr_bringup')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    # Path to Launch files (from File 2)
    teleop_joy_launch = PathJoinSubstitution([amr_bringup_pkg, 'launch', 'teleop_joy.launch.py'])
    merger_launch = PathJoinSubstitution([ira_laser_tools_pkg, 'launch', 'laserscan_multi_merger_custom.launch.py'])
    amr_robot_description_launch = PathJoinSubstitution([amr_robot_description_pkg, 'launch', 'display.launch.py'])
    amr_lidar_launch = PathJoinSubstitution([sllidar_ros2_pkg, 'launch', 'amr_lidar.launch.py'])
    ros2_nogo_nav_launch = PathJoinSubstitution([amr_nav2_pkg, 'launch', 'ros2_nogo_nav.launch.py'])
    amr_pose_launch = PathJoinSubstitution([amr_pose_pkg, 'launch', 'amr_pose.launch.py'])
    switch_map_launch = PathJoinSubstitution([switch_map_pkg, 'launch', 'switch_map.launch.py'])

    # Path to Config files
    merger_config = PathJoinSubstitution([ira_laser_tools_pkg, 'config', 'default.yaml'])

    # ==========================================
    # 2. Launch Arguments
    # ==========================================

    # Argument: Use Sim Time (Consolidated)
    # Defaulting to 'true' as this seems to be for Isaac Sim based on File 2
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false', 
        description='Use simulation (Isaac/Gazebo) clock if true'
    )

    # Argument: RViz Config (From File 1)
    declare_rviz_config = DeclareLaunchArgument(
        'rviz_config',
        default_value='AMR100_check.rviz',
        description='RViz configuration file name (in amr_bringup/rviz/)'
    )

    # Create LaunchConfigurations to use in nodes
    use_sim_time = LaunchConfiguration('use_sim_time')
    rviz_config_file = LaunchConfiguration('rviz_config')

    # ==========================================
    # 3. Nodes 
    # ==========================================

    # Node: RViz2
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', PathJoinSubstitution([amr_bringup_path_str, 'rviz', 'AMR500.rviz'])],
        parameters=[{'use_sim_time': use_sim_time}]
    )


    # ==========================================
    # 4. Included Launch Files (From File 2)
    # ==========================================

    amr_description_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(amr_robot_description_launch),
        launch_arguments={
            'robot_model': robot_model
        }.items()
    )
    
    # Teleop Joy
    teleop_launch_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(teleop_joy_launch),
        launch_arguments={
            'use_sim_time': use_sim_time,
        }.items()
    )
    merger_launch_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(merger_launch),
        launch_arguments={
            'config_file': merger_config,
            'use_sim_time': use_sim_time,
        }.items()
    )
    amr_lidar_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(amr_lidar_launch),
        launch_arguments={
            'use_sim_time': use_sim_time,
        }.items()
    )
    amr_nav2_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(ros2_nogo_nav_launch),
        launch_arguments={
            'use_sim_time': use_sim_time,
        }.items()
    )
    amr_pose_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(amr_pose_launch),
        launch_arguments={
            'use_sim_time': use_sim_time,
        }.items()
    )
    switch_map_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(switch_map_launch),
        launch_arguments={
            'use_sim_time': use_sim_time,
        }.items()
    )


    # ==========================================
    # 5. Return Description
    # ==========================================
    return LaunchDescription([
        # Arguments
        declare_use_sim_time,
        declare_rviz_config,

        # Processing & Logic
        amr_description_cmd,
        #teleop_launch_cmd,
        merger_launch_cmd,
        amr_lidar_cmd,
        amr_nav2_cmd,
        amr_pose_cmd,
        switch_map_cmd,

        # Visualization
        rviz_node
    ])
