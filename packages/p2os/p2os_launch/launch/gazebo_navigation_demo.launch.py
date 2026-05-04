"""
Gazebo仿真 + 导航演示 launch 文件

这个launch文件启动：
1. Gazebo仿真环境
2. Robot State Publisher（机器人状态发布）
3. 在Gazebo中生成机器人
4. Navigation2 导航栈
5. RVIZ2 可视化
"""

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, FindExecutable, Command
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # 参数声明
    declare_robot_model = DeclareLaunchArgument(
        'robot_model',
        default_value='pioneer3dx',
        description='机器人型号: pioneer3dx 或 pioneer3at'
    )
    
    declare_use_nav2 = DeclareLaunchArgument(
        'use_nav2',
        default_value='true',
        description='是否启动Navigation2导航栈'
    )
    
    declare_use_rviz = DeclareLaunchArgument(
        'use_rviz',
        default_value='true',
        description='是否启动RVIZ2可视化'
    )

    robot_model = LaunchConfiguration('robot_model')
    use_nav2 = LaunchConfiguration('use_nav2')
    use_rviz = LaunchConfiguration('use_rviz')

    # 获取包路径
    p2os_urdf_share = FindPackageShare('p2os_urdf')
    p2os_launch_share = FindPackageShare('p2os_launch')
    
    # ===== 1. Robot State Publisher (发布robot_description) =====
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

    # ===== 2. Gazebo仿真 =====
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('gazebo_ros'),
                'launch',
                'empty_world.launch.py'
            ])
        ),
        launch_arguments={
            'verbose': 'false',
            'pause': 'false',
            'world_file': '',  # 使用默认的空世界
        }.items()
    )

    # ===== 3. 在Gazebo中生成机器人 =====
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='urdf_spawner',
        output='screen',
        arguments=[
            '-topic', '/robot_description',
            '-entity', 'pioneer',
            '-z', '0.05'
        ]
    )

    # ===== 4. 静态坐标变换发布（base_link到激光雷达） =====
    tf_static = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_link_to_laser_tf',
        output='screen',
        arguments=[
            '--x', '0.0',
            '--y', '0.0',
            '--z', '0.1397',  # 激光雷达高度
            '--roll', '0',
            '--pitch', '0',
            '--yaw', '0',
            'base_link',
            'laser'
        ]
    )

    # ===== 5. Navigation2 导航栈 (可选) =====
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([p2os_launch_share, 'launch', 'navigation.launch.py'])
        ),
        launch_arguments={
            'mock_hardware': 'false'
        }.items(),
        condition=LogInfo(msg='Navigation2启动')  # 简单条件显示
    )

    # ===== 6. RVIZ2可视化 (可选) =====
    rviz_config_file = PathJoinSubstitution([
        p2os_launch_share,
        'rviz',
        'gazebo_nav_demo.rviz'
    ])
    
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file],
        condition=LogInfo(msg='RVIZ2可视化启动')  # 简单条件显示
    )

    return LaunchDescription([
        # 参数声明
        declare_robot_model,
        declare_use_nav2,
        declare_use_rviz,
        
        # 核心节点
        rsp_node,
        gazebo_launch,
        spawn_entity,
        tf_static,
        
        # 可选节点
        # nav2_launch,  # 暂时注释掉，因为需要更多配置
        # rviz_node,    # 暂时注释掉，先用Gazebo GUI
    ])
