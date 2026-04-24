from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    # 🔧 可設定參數
    x_arg = DeclareLaunchArgument(
        'x',
        default_value='0.0',
        description='Initial pose x'
    )

    y_arg = DeclareLaunchArgument(
        'y',
        default_value='0.0',
        description='Initial pose y'
    )

    yaw_arg = DeclareLaunchArgument(
        'yaw',
        default_value='0.0',
        description='Initial pose yaw (rad)'
    )

    x = LaunchConfiguration('x')
    y = LaunchConfiguration('y')
    yaw = LaunchConfiguration('yaw')

    # 🧠 Initial Pose Node
    initial_pose_node = Node(
        package='amr_pose',
        executable='initial_pose_publisher',
        name='initial_pose_publisher',
        output='screen',
        parameters=[{
            'x': x,
            'y': y,
            'yaw': yaw
        }]
    )

    # 🔄 odom → base_link TF node
    odom_tf_node = Node(
        package='amr_pose',
        executable='odom2baselink',
        name='odom2baselink',
        output='screen'
    )

    return LaunchDescription([
        x_arg,
        y_arg,
        yaw_arg,
        initial_pose_node,
        odom_tf_node
    ])