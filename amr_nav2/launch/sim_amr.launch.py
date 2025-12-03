import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node

def generate_launch_description():
    # 獲取套件共享目錄
    amr_bringup_dir = get_package_share_directory('amr_bringup')
    amr_navigation_dir = get_package_share_directory('amr_nav2')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup') # Nav2 官方的 bringup 包

    # 宣告啟動參數並設置預設值
    namespace = LaunchConfiguration('namespace')
    use_sim_time = LaunchConfiguration('use_sim_time', default='true') # 預設為 true 以配合 Gazebo
    autostart = LaunchConfiguration('autostart', default='true') # 預設為 true，讓 Nav2 自動啟動
    params_file = LaunchConfiguration('params_file')
    map_yaml_file = LaunchConfiguration('map_yaml_file')
    use_rviz = LaunchConfiguration('use_rviz')

    # 定義 Nav2 核心組件參數檔案路徑
    # 這是您客製化所有 Nav2 節點參數的 YAML 檔案
    # 建議從 nav2_bringup/params/nav2_params.yaml 複製並修改，然後放到您的 amr_bringup/config/
    default_params_file = os.path.join(amr_bringup_dir, 'config', 'nav2_params.yaml')
    default_empty_params_file = os.path.join(amr_bringup_dir, 'config', 'map.yaml')

    # 定義地圖檔案路徑
    # 這是您的地圖 YAML 檔案，其中會指向地圖圖片 .pgm 或 .png
    default_map_yaml_file = os.path.join(amr_bringup_dir, 'maps', 'hospital.yaml')

    # Rviz2 配置檔案路徑
    rviz_config_path = os.path.join(
        amr_bringup_dir,
        'rviz',
        'tb3_gazebo.rviz' # 確保這個文件存在於 amr_bringup/rviz
    )

    # 宣告 LaunchArguments
    declare_namespace_cmd = DeclareLaunchArgument(
        'namespace',
        default_value='',
        description='Top-level namespace'
    )
    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )
    declare_autostart_cmd = DeclareLaunchArgument(
        'autostart',
        default_value='true',
        description='Automatically startup the nav2 stack'
    )
    declare_params_file_cmd = DeclareLaunchArgument(
        'params_file',
        default_value=default_params_file,
        description='Full path to the ROS2 parameters file to use for all launched nodes'
    )
    declare_map_yaml_cmd = DeclareLaunchArgument(
        'map_yaml_file',
        default_value=default_map_yaml_file,
        description='Full path to map file to load'
    )
    declare_use_rviz_cmd = DeclareLaunchArgument(
        'use_rviz',
        default_value='true',
        description='Whether to start RVIZ2'
    )

    # 包含 Nav2 的 bringup_launch.py，它會負責啟動所有 Nav2 節點和 LifecycleManager
    nav2_bringup_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'namespace': namespace,
            'use_sim_time': use_sim_time,
            'autostart': autostart,
            'params_file': params_file, # 傳遞主參數檔案
            'map': default_map_yaml_file, # 傳遞地圖檔案路徑
            'yaml_filename': default_map_yaml_file
            # 注意：這裡不直接傳遞 default_bt_xml_filepath，因為它應該在 nav2_params.yaml 中配置
        }.items()
    )

    # 初始姿態發布器 (您的自定義節點)
    initial_pose_publisher = Node(
        package='amr_pose',
        executable='initial_pose_publisher',
        name='initial_pose_publisher',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}] # 確保這個節點也使用模擬時間
    )

    # Rviz2 節點 (Conditional launch, 只有當 use_rviz 為 true 時才啟動)
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_path],
        parameters=[{'use_sim_time': use_sim_time}],
        # condition=PythonExpression(['"', use_rviz, '" == "true"']) # 根據 use_rviz 參數判斷是否啟動
    )

    # 創建 LaunchDescription 並添加所有 Actions
    ld = LaunchDescription()

    # 設置全局日誌級別為 DEBUG (建議在調試時使用)
    ld.add_action(SetEnvironmentVariable('RCUTILS_LOGGING_ROOT_LEVEL', 'DEBUG'))
    ld.add_action(SetEnvironmentVariable('RCUTILS_LOGGING_USE_STDOUT', '1'))

    # 宣告參數
    ld.add_action(declare_namespace_cmd)
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_autostart_cmd)
    ld.add_action(declare_params_file_cmd)
    ld.add_action(declare_map_yaml_cmd)
    ld.add_action(declare_use_rviz_cmd)

    # 啟動 Nav2 堆棧 (包含所有 Nav2 節點和 LifecycleManager)
    ld.add_action(nav2_bringup_cmd)

    # 啟動初始姿態發布器
    ld.add_action(initial_pose_publisher)

    # 啟動 Rviz2
    ld.add_action(rviz_node)

    return ld