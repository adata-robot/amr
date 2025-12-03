import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, Command, FindExecutable, EqualsSubstitution
from launch.conditions import IfCondition # --- IMPORT: For conditional launching ---
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # --- Define launch arguments ---
    robot_model_arg = DeclareLaunchArgument(
        'robot_model', 
        default_value='AMR200_simplify',
        description='The model of the robot to launch (e.g., AMR200_simplify, AMR300_simplify)'
    )
    # --- You might need these arguments if they aren't already in your file ---
    init_x_arg = DeclareLaunchArgument('init_x', default_value='0.0')
    init_y_arg = DeclareLaunchArgument('init_y', default_value='0.0')
    init_a_arg = DeclareLaunchArgument('init_a', default_value='0.0')
    
    pkg_path = get_package_share_directory('amr_robot_description')
    
    xacro_file_path = PathJoinSubstitution([
        pkg_path, 'robots', [LaunchConfiguration('robot_model'), '.urdf.xacro']
    ])
    
    robot_description = Command([
        PathJoinSubstitution([FindExecutable(name='xacro')]),
        ' ',
        xacro_file_path
    ])

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description},
                    {'use_sim_time': True}]
    )

    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', LaunchConfiguration('robot_model'),
            '-x', LaunchConfiguration('init_x'),
            '-y', LaunchConfiguration('init_y'),
            '-Y', LaunchConfiguration('init_a')
        ],
        output='screen'
    )

    # --- START: NEW SECTION FOR CONDITIONAL CONTROLLERS ---

    # Condition to check if the robot model is AMR300_simplify
    is_amr300_condition = IfCondition(
        EqualsSubstitution(LaunchConfiguration('robot_model'), 'AMR300_simplify')
    )


    # Spawner for the Joint State Broadcaster
    spawn_joint_state_broadcaster = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
        condition=is_amr300_condition # --- Apply the condition ---
    )

    # Spawner for the Lift Trajectory Controller
    spawn_lift_controller = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['lift_joint_position_controller', '--controller-manager', '/controller_manager'], 
        condition=is_amr300_condition
    )
    
    # --- END: NEW SECTION ---

    return LaunchDescription([
        # Arguments
        robot_model_arg,
        init_x_arg,
        init_y_arg,
        init_a_arg,
        
        # Core Nodes
        robot_state_publisher_node,
        spawn_entity_node,
        
        # --- ADDED: The two new controller spawner nodes ---
        spawn_joint_state_broadcaster,
        spawn_lift_controller,
    ])