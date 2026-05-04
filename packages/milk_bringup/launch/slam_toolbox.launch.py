#!/usr/bin/env python3
"""
SLAM Toolbox Launch File
Launches SLAM Toolbox for 2D mapping with Pioneer 3DX + LiDAR

Modes:
  mapping      - Create new map (default)
  localization - Localize on existing map

To save a map (run separately after mapping):
  ros2 run nav2_map_server map_saver_cli -f ~/milk_dragon_ws/maps/my_map
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
import os


def generate_launch_description():
    """Generate launch description for SLAM Toolbox"""

    # ---------- Arguments ----------
    mode_arg = DeclareLaunchArgument(
        'mode',
        default_value='mapping',
        choices=['mapping', 'localization'],
        description='SLAM mode: mapping (create new map) or localization (use existing map)'
    )

    scan_topic_arg = DeclareLaunchArgument(
        'scan_topic',
        default_value='/scan',
        description='LiDAR scan topic'
    )

    map_file_arg = DeclareLaunchArgument(
        'map_file',
        default_value='/tmp/my_map',
        description='Map file path (used only in localization mode)'
    )

    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation time'
    )

    use_fake_odom_arg = DeclareLaunchArgument(
        'use_fake_odom',
        default_value='false',
        description='Publish a static odom->base_link TF (for testing without real odometry)'
    )

    # ---------- Config ----------
    config_file = os.path.expanduser(
        '~/milk_dragon_ws/src/milk_bringup/config/slam/slam_toolbox.yaml'
    )

    mode = LaunchConfiguration('mode')
    scan_topic = LaunchConfiguration('scan_topic')
    map_file = LaunchConfiguration('map_file')
    use_sim_time = LaunchConfiguration('use_sim_time')

    # ---------- Conditions ----------
    is_mapping = IfCondition(PythonExpression(["'", mode, "' == 'mapping'"]))
    is_localization = IfCondition(PythonExpression(["'", mode, "' == 'localization'"]))

    # ---------- SLAM Toolbox: MAPPING ----------
    # No map_file_name parameter -> won't try to load a non-existent map
    slam_mapping = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        namespace='',
        parameters=[
            config_file,
            {
                'use_sim_time': use_sim_time,
                'scan_topic': scan_topic,
                'mode': 'mapping',
            }
        ],
        remappings=[
            ('/scan', scan_topic),
        ],
        output='screen',
        condition=is_mapping,
    )

    # ---------- SLAM Toolbox: LOCALIZATION ----------
    slam_localization = Node(
        package='slam_toolbox',
        executable='localization_slam_toolbox_node',
        name='slam_toolbox',
        namespace='',
        parameters=[
            config_file,
            {
                'use_sim_time': use_sim_time,
                'scan_topic': scan_topic,
                'map_file_name': map_file,
                'map_start_at_dock': True,
                'mode': 'localization',
            }
        ],
        remappings=[
            ('/scan', scan_topic),
        ],
        output='screen',
        condition=is_localization,
    )

    # ---------- Static TFs ----------
    # odom -> base_link (only for testing without real odometry)
    static_tf_odom_base = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_odom_to_base',
        arguments=[
            '--x', '0', '--y', '0', '--z', '0',
            '--roll', '0', '--pitch', '0', '--yaw', '0',
            '--frame-id', 'odom', '--child-frame-id', 'base_link'
        ],
        output='screen',
        condition=IfCondition(LaunchConfiguration('use_fake_odom')),
    )

    # base_link -> laser
    static_tf_base_laser = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_base_to_laser',
        arguments=[
            '--x', '0', '--y', '0', '--z', '0',
            '--roll', '0', '--pitch', '0', '--yaw', '0',
            '--frame-id', 'base_link', '--child-frame-id', 'laser'
        ],
        output='screen'
    )

    # ---------- Log ----------
    log_mode = LogInfo(
        msg=['SLAM Toolbox launched in ', mode, ' mode']
    )

    return LaunchDescription([
        # Arguments
        mode_arg,
        scan_topic_arg,
        map_file_arg,
        use_sim_time_arg,
        use_fake_odom_arg,

        # Log info
        log_mode,

        # Static TF publishers
        static_tf_odom_base,
        static_tf_base_laser,

        # SLAM nodes (only one runs based on mode)
        slam_mapping,
        slam_localization,
    ])
