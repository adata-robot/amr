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
    
    # Paths to packages (using FindPackageShare for lazy loading where possible)
    cropper_pkg = FindPackageShare('laserscan_cropper')
    amr_bringup_pkg = FindPackageShare('amr_bringup')
    ira_laser_tools_pkg = FindPackageShare('ira_laser_tools')
    
    # We need the string path for RViz path construction as per the original file
    amr_bringup_path_str = get_package_share_directory('amr_bringup')

    # Path to Launch files (from File 2)
    laserscan_cropper_launch = PathJoinSubstitution([cropper_pkg, 'launch', 'laserscan_cropper.launch.py'])
    teleop_joy_launch = PathJoinSubstitution([amr_bringup_pkg, 'launch', 'teleop_joy.launch.py'])
    merger_launch = PathJoinSubstitution([ira_laser_tools_pkg, 'launch', 'laserscan_multi_merger_custom.launch.py'])
    
    # Path to Config files
    merger_config = PathJoinSubstitution([ira_laser_tools_pkg, 'config', 'isaac_amr100_merger.yaml'])

    # ==========================================
    # 2. Launch Arguments
    # ==========================================

    # Argument: Use Sim Time (Consolidated)
    # Defaulting to 'true' as this seems to be for Isaac Sim based on File 2
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true', 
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
        arguments=['-d', PathJoinSubstitution([amr_bringup_path_str, 'rviz', rviz_config_file])],
        parameters=[{'use_sim_time': use_sim_time}]
    )

    # Static Transform Publishers
    # (Essential for the merger to know where the lasers are)
    base_link_to_front_lidar = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_link_to_front_lidar',
        arguments=['0.2982', '-0.1956', '0.24667', '2.3562', '0', '0', 'base_link', 'front_laser']
    )

    base_link_to_rear_lidar = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_link_to_rear_lidar',
        arguments=['-0.29577', '0.1984', '0.24667', '-0.7862', '0', '0', 'base_link', 'rear_laser']
    )

    # ==========================================
    # 4. Included Launch Files (From File 2)
    # ==========================================

    # Laserscan Cropper
    cropper_launch_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(laserscan_cropper_launch),
        launch_arguments={
            'front_input_topic': '/front_scan',
            'front_output_topic': '/front_scan_cropped',
            'rear_input_topic': '/rear_scan',
            'rear_output_topic': '/rear_scan_cropped',
            'use_sim_time': use_sim_time,
        }.items()
    )
    
    # Teleop Joy
    teleop_launch_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(teleop_joy_launch),
        launch_arguments={
            'use_sim_time': use_sim_time,
        }.items()
    )
    
    # Laserscan Multi Merger
    merger_launch_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(merger_launch),
        launch_arguments={
            'config_file': merger_config,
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
        
        # TFs (Needed for merger)
        base_link_to_front_lidar,
        base_link_to_rear_lidar,

        # Processing & Logic
        cropper_launch_cmd,
        teleop_launch_cmd,
        merger_launch_cmd,

        # Visualization
        rviz_node
    ])