"""
简化版Gazebo仿真launch - 快速启动

这是一个最小化的Gazebo仿真配置，用于基础测试。
"""

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, FindExecutable, Command
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # 参数
    declare_robot_model = DeclareLaunchArgument(
        'robot_model',
        default_value='pioneer3dx',
        description='机器人型号'
    )
    robot_model = LaunchConfiguration('robot_model')

    # 包路径 - 使用备用方法
    try:
        p2os_urdf_share = get_package_share_directory('p2os_urdf')
    except Exception:
        # 备用：直接使用install路径
        p2os_urdf_share = os.path.join(os.path.expanduser('~'), 'igvc_ws', 'install', 'p2os_urdf', 'share', 'p2os_urdf')
        if not os.path.exists(p2os_urdf_share):
            # 再试一次：使用src路径
            p2os_urdf_share = os.path.join(os.path.expanduser('~'), 'igvc_ws', 'src', 'p2os', 'p2os_urdf')

    # Robot State Publisher - 发布URDF和TF
    robot_description = Command([
        FindExecutable(name='xacro'), ' ',
        PathJoinSubstitution([p2os_urdf_share, 'defs', [robot_model, '.xacro']])
    ])

    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'publish_frequency': 30.0
        }]
    )

    # 启动Gazebo（空世界） — 使用系统可执行文件，避免依赖包内 libexec 查找
    gazebo = ExecuteProcess(
        cmd=[
            FindExecutable(name='gazebo'),
            '--verbose',
            '-s', 'libgazebo_ros_init.so',
            '-s', 'libgazebo_ros_factory.so'
        ],
        name='gazebo',
        output='screen'
    )

    # 注意：spawn 在 launch 中自动处理会面临环境变量冲突（特别是 conda Python）
    # 解决方案：launch 只启动 Gazebo + robot_state_publisher，
    # 然后在另一个终端手动用系统 python3 执行 spawn_entity.py
    # 这避免了环境污染问题，更可靠。

    return LaunchDescription([
        declare_robot_model,
        rsp_node,
        gazebo,
        # 注意：spawn_entity 被移除，改为手动 spawn（见 QUICK_START_VERIFIED.md）
    ])
