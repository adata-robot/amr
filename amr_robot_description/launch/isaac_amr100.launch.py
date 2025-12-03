import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node

def generate_launch_description():
    # Get package paths
    description_pkg_path = get_package_share_directory('amr_robot_description')
    bringup_pkg_path = get_package_share_directory('amr_bringup')

    # Launch Configuration Variables
    robot_model = LaunchConfiguration('robot_model')
    rviz_config_file = LaunchConfiguration('rviz_config')
    use_sim_time = LaunchConfiguration('use_sim_time')

    # Declare Launch Arguments
    # declare_robot_model = DeclareLaunchArgument(
    #     'robot_model',
    #     default_value='AMR100_simplify',
    #     description='The model of the robot to visualize (e.g., AMR100_simplify)'
    # )

    declare_rviz_config = DeclareLaunchArgument(
        'rviz_config',
        default_value='AMR100_check.rviz',
        description='RViz configuration file name (in amr_bringup/rviz/)'
    )
    
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true'
    )

    # Path to the Xacro file
    xacro_file = PathJoinSubstitution([
        description_pkg_path,
        'robots',
        [robot_model, '.urdf.xacro']
    ])

    # Robot Description Command (Run xacro)
    robot_description_content = Command([
        PathJoinSubstitution([FindExecutable(name='xacro')]),
        ' ',
        xacro_file
    ])
    
    # robot_description = {'robot_description': robot_description_content}

    # # Node: Robot State Publisher
    # robot_state_publisher_node = Node(
    #     package='robot_state_publisher',
    #     executable='robot_state_publisher',
    #     output='both',
    #     parameters=[robot_description, {'use_sim_time': use_sim_time}]
    # )

    # Node: Joint State Publisher GUI (for manipulating joints)
    # joint_state_publisher_gui_node = Node(
    #     package='joint_state_publisher_gui',
    #     executable='joint_state_publisher_gui',
    #     name='joint_state_publisher_gui',
    #     output='screen'
    # )

    # Node: RViz2
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', PathJoinSubstitution([bringup_pkg_path, 'rviz', rviz_config_file])],
        parameters=[{'use_sim_time': use_sim_time}]
    )

    # Static Transform Publishers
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

    return LaunchDescription([
        declare_rviz_config,
        declare_use_sim_time,
        rviz_node,
        base_link_to_front_lidar,
        base_link_to_rear_lidar
    ])