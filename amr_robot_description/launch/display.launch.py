from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node

def generate_launch_description():
    # Get package paths
    description_pkg_path = get_package_share_directory('amr_robot_description')

    # Launch Configuration Variables
    config_root = LaunchConfiguration('config_root')
    robot_model = LaunchConfiguration('robot_model')
    rviz_config_file = LaunchConfiguration('rviz_config')
    use_sim_time = LaunchConfiguration('use_sim_time')

    # Declare Launch Arguments
    declare_config_root = DeclareLaunchArgument(
        'config_root',
        default_value='/home/adata/ros2_amr50/service/config/AMR50',
        description='External config root path'
    )

    declare_robot_model = DeclareLaunchArgument(
        'robot_model',
        default_value='AMR100_simplify',
        description='The model of the robot to visualize (e.g., AMR100_simplify)'
    )

    declare_rviz_config = DeclareLaunchArgument(
        'rviz_config',
        default_value=[robot_model, '.rviz'],
        description='RViz configuration file name (in config_root/rviz/)'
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
    
    robot_description = {'robot_description': robot_description_content}

    # Node: Robot State Publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='both',
        parameters=[robot_description, {'use_sim_time': use_sim_time}]
    )

    # Node: RViz2
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', PathJoinSubstitution([config_root, 'rviz', rviz_config_file])],
        parameters=[{'use_sim_time': use_sim_time}]
    )

    return LaunchDescription([
        declare_config_root,
        declare_robot_model,
        declare_rviz_config,
        declare_use_sim_time,
        robot_state_publisher_node,
        #rviz_node
    ])
