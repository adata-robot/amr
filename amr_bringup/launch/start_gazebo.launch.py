import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution

def generate_launch_description():
  """
    Purpose:
    This launch file is dedicated to initializing the Gazebo Classic simulation environment.
    It is designed to be included by a higher-level launch file and is responsible for
    starting the Gazebo server, loading a world, and spawning a specified robot model.

    Usage & Parameters:
    This file's parameters are typically set by the parent launch file that includes it.
    
    - `use_sim_time` (bool, default: 'true'): 
      Configures nodes to use the simulation time provided by Gazebo.

    - `world_name` (string, default: 'hospital.world'):
      The filename of the Gazebo world to load from the 'amr_bringup/worlds' directory.

    - `robot_name` (string):
      The name of the robot model, which is passed to the robot description launch file. (e.g. AMR200_simplify)

    - `init_x`, `init_y`, `init_a` (string, default: '0.0'):
      The initial pose of the robot when it's spawned in the Gazebo world. 
      'x' and 'y' are positions, and 'a' is the yaw angle in radians.

    Execution Flow:
    1.  **Launch Gazebo Environment**:
        - Includes `gazebo.launch.py` from the official `gazebo_ros` package.
        - This action starts the Gazebo server (`gzserver`) and the graphical client (`gzclient`).
        - It loads the world file specified by the `world_name` argument.

    2.  **Spawn Robot Model (Delayed)**:
        - A `TimerAction` imposes a 5-second delay. This is a crucial step to prevent a race
          condition by ensuring the Gazebo environment is fully loaded before attempting to
          spawn the robot.
        - After the delay, it includes `robot_state.launch.py` from the `amr_robot_description` package.
        - This sub-launch file handles loading the robot's URDF, starting the `robot_state_publisher`,
          and running the `spawner` node to add the robot model to the simulation at the specified
          initial pose (`init_x`, `init_y`, `init_a`).
    """
    # === 1. Package and File Path Setup ===
  amr_bringup_dir = get_package_share_directory('amr_bringup')
  robot_description_pkg = get_package_share_directory('amr_robot_description')
  gazebo_ros_dir = get_package_share_directory('gazebo_ros')

  # === 2. Launch Argument Configuration ===
  world_name = LaunchConfiguration('world_name')
  robot_name = LaunchConfiguration('robot_name')
  
  # Arguments for the robot's initial starting position in the world.
  declare_init_x_arg = DeclareLaunchArgument('init_x', default_value='0.0', description='Initial x position')
  declare_init_y_arg = DeclareLaunchArgument('init_y', default_value='0.0', description='Initial y position')
  declare_init_a_arg = DeclareLaunchArgument('init_a', default_value='0.0', description='Initial yaw angle')

  # === 3. Define Core Launch Actions ===
  
  # Action to start the Gazebo simulation environment.
  world_path = PathJoinSubstitution([amr_bringup_dir, 'worlds', world_name])
  gazebo_cmd = IncludeLaunchDescription(
      PythonLaunchDescriptionSource(
          os.path.join(gazebo_ros_dir, 'launch', 'gazebo.launch.py')
      ),
      launch_arguments={
          'world': world_path,
          'verbose': 'true', # Provides more detailed Gazebo output for debugging.
          'gui': 'true',     # Starts the Gazebo graphical interface.
      }.items()
  )
  
  # Action to bring up the robot's description, state publishers, and spawn it in Gazebo.
  robot_launch_cmd = IncludeLaunchDescription(
      PythonLaunchDescriptionSource(
          os.path.join(robot_description_pkg, 'launch', 'robot_state.launch.py')
      ),
      launch_arguments={
          'use_sim_time': LaunchConfiguration('use_sim_time'),
          'robot_model': LaunchConfiguration("robot_name"),
          'init_x': LaunchConfiguration('init_x'),
          'init_y': LaunchConfiguration('init_y'),
          'init_a': LaunchConfiguration('init_a')
      }.items()
  )

  # Use a TimerAction to delay the robot's launch, ensuring Gazebo is fully loaded first.
  delayed_robot_launch = TimerAction(
      period=5.0,
      actions=[
          robot_launch_cmd
      ]
  )

  # === 4. Assemble the Launch Description ===
  ld = LaunchDescription()
  
  # Declare the launch arguments that are specific to this file or need a default.
  # *** IMPORTANT CHANGE ***
  # We have removed the DeclareLaunchArgument for 'world_name' and 'robot_name'
  # because they are declared and passed by the parent launch file.
  ld.add_action(DeclareLaunchArgument('use_sim_time', default_value='true'))
  ld.add_action(declare_init_x_arg)
  ld.add_action(declare_init_y_arg)
  ld.add_action(declare_init_a_arg)

  # Add the actions to be executed.
  ld.add_action(gazebo_cmd)
  ld.add_action(delayed_robot_launch)

  return ld
