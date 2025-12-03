# Copyright 2025 
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch.conditions import IfCondition

def generate_launch_description():
    """
    Purpose:
    This is the main, top-level launch file for the AMR navigation project.
    It serves as the central entry point to bring up the entire simulation and navigation stack
    for a complete demonstration of autonomous navigation using a pre-built map.

    Usage & Parameters:
    This launch file can be configured at runtime by passing arguments via the command line.
    Example:
    `ros2 launch amr_bringup main_navigation.launch.py world_name:=my_custom_world.world`

    - `use_sim_time` (bool, default: 'true'):
      Tells all nodes to use the simulation clock published by Gazebo. Essential for simulation.

    - `world_name` (string, default: 'hospital.world'):
      The name of the .world file to load in Gazebo, located in the 'amr_bringup/worlds' directory.

    - `robot_name` (string, default: 'AMR200_simplify'):
      The name of the robot model to be spawned in Gazebo. (The name is the model name e.g. AMR200_simplify, AMR80_simplify, AMR50_simplify)

    Orchestration Details:
    1.  **Starts the Gazebo Simulation**:
        - Includes `start_gazebo_mod.launch.py` from the `amr_bringup` package.
        - This sub-launch file is responsible for starting the Gazebo server and GUI client,
          loading the specified `world_name`, and spawning the `robot_name` model.

    3.  **Starts Visualization**:
        - Launches the `rviz2` node.
        - Uses the `-d` flag to load a pre-configured workspace from `tb3_gazebo.rviz`.
        - A `TimerAction` delays this step by 10 seconds to allow the simulation and Nav2
          nodes to initialize properly, preventing startup race conditions.
    """
    # === 1. Package and File Path Setup ===
    # Find the share directories of our ROS 2 packages to locate files.
    amr_bringup_dir = get_package_share_directory('amr_bringup')
    ira_laser_tools_dir = get_package_share_directory('ira_laser_tools')

    # === 2. Launch Argument Configuration ===
    # These configurations can be overridden from the command line (e.g., `ros2 launch ... world_name:=my_world.world`)
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    world_name = LaunchConfiguration('world_name', default='hospital.world')
    robot_name = LaunchConfiguration('robot_name', default='AMR200_simplify')

    use_joy = LaunchConfiguration('use_joy', default='true')
    use_rviz = LaunchConfiguration('use_rviz', default='true')
    rviz_config_path = PathJoinSubstitution([
        amr_bringup_dir,
        'rviz',
        [robot_name, '.rviz'] # This list performs the concatenation
    ])
    
    # === 3. Define Core Launch Actions ===
    
    # Action to include and run the Gazebo launch file.
    # This is responsible for starting the simulation environment and spawning the robot.
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(amr_bringup_dir, 'launch', 'start_gazebo.launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'world_name': world_name,
            'robot_name': robot_name,
        }.items()
    )

    # Action to start the RViz2 visualization tool.
    # The '-d' argument loads a pre-configured layout.
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_path],
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(use_rviz)
    )

    # Use a TimerAction to delay the launch of RViz.
    # This gives Gazebo and Nav2 nodes time to initialize properly before RViz tries to connect.
    delayed_rviz_launch = TimerAction(
        period=10.0, # Delay in seconds.
        actions=[rviz_node]
    )

    # Action to launch the laserscan_multi_merger node
    laser_merger_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ira_laser_tools_dir, 'launch', 'laserscan_multi_merger_custom.launch.py')
        ),
        # Pass the use_sim_time argument down
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )

    # Action to launch the joystick teleop nodes
    teleop_joy_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(amr_bringup_dir, 'launch', 'teleop_joy.launch.py')
        ),
        # Pass the use_sim_time argument down
        launch_arguments={'use_sim_time': use_sim_time}.items(),
        condition=IfCondition(use_joy)
    )


    # === 4. Assemble the Launch Description ===
    
    # Create the LaunchDescription object.
    ld = LaunchDescription()

    # Declare the launch arguments, making them available to the user from the command line.
    ld.add_action(DeclareLaunchArgument('use_sim_time', default_value='true', description='Use simulation (Gazebo) clock if true'))
    ld.add_action(DeclareLaunchArgument('world_name', default_value='hospital.world', description='Gazebo world file name'))
    ld.add_action(DeclareLaunchArgument('robot_name', default_value='AMR200_simplify', description='Name of the robot entity'))
    ld.add_action(DeclareLaunchArgument('use_joy', default_value='true', description='Enable joystick teleoperation'))
    ld.add_action(DeclareLaunchArgument('use_rviz', default_value='true', description='Enable rviz2 visualization'))

    # Add the defined actions to the LaunchDescription.
    # These will be executed when the launch file is run.
    ld.add_action(gazebo_launch)
    ld.add_action(laser_merger_launch)
    ld.add_action(teleop_joy_launch)
    ld.add_action(delayed_rviz_launch)

    return ld