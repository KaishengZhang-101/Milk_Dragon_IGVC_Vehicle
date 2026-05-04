#!/usr/bin/env python3
"""Launch teleop (joy) together with p2os_driver.

This is a ROS2 replacement for the original XML `p2os_teleop_joy.launch`.

Usage:
  ros2 launch p2os_launch p2os_teleop_joy.launch.py
  ros2 launch p2os_launch p2os_teleop_joy.launch.py port:=/dev/pioneer
  ros2 launch p2os_launch p2os_teleop_joy.launch.py joy_device:=/dev/input/js1 log_level:=debug
"""
import os
import yaml

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    """Generate launch description for p2os teleop with joy controller."""
    
    # Load default port from config file
    try:
        pkg_share = get_package_share_directory('p2os_launch')
        config_file = os.path.join(pkg_share, 'config', 'p2os_config.yaml')
        default_port = '/dev/ttyUSB1'  # Fallback default
        
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
                if config and 'p2os' in config and 'ros__parameters' in config['p2os']:
                    default_port = config['p2os']['ros__parameters'].get('port', default_port)
    except Exception as e:
        default_port = '/dev/ttyUSB1'  # Fallback if anything fails
    
    # Launch argument configurations
    mock_hw = LaunchConfiguration('mock_hardware')
    port = LaunchConfiguration('port')
    joy_device = LaunchConfiguration('joy_device')
    joy_deadzone = LaunchConfiguration('joy_deadzone')
    log_level = LaunchConfiguration('log_level')

    declare_mock = DeclareLaunchArgument(
        'mock_hardware',
        default_value='false',
        description='Run driver without real serial hardware'
    )
    
    declare_port = DeclareLaunchArgument(
        'port',
        default_value=default_port,
        description='Serial port device for p2os (e.g., /dev/ttyUSB0, /dev/pioneer, /dev/ttyACM0)'
    )
    
    declare_joy_device = DeclareLaunchArgument(
        'joy_device',
        default_value='/dev/input/js0',
        description='Joystick device path (e.g., /dev/input/js0, /dev/input/js1)'
    )
    
    declare_joy_deadzone = DeclareLaunchArgument(
        'joy_deadzone',
        default_value='0.05',
        description='Joystick deadzone threshold (0.0-1.0)'
    )
    
    declare_log_level = DeclareLaunchArgument(
        'log_level',
        default_value='info',
        description='Log level for nodes (debug, info, warn, error)'
    )

    # Include the p2os driver launch
    p2os_launch_dir = get_package_share_directory('p2os_launch')
    driver_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'p2os_driver.launch.py')),
        launch_arguments={
            'mock_hardware': mock_hw,
            'port': port,
        }.items(),
    )

    # Teleop node (p2os_teleop binary)
    # Note: p2os_teleop includes built-in motor state publishing at 10 Hz
    teleop_node = Node(
        package='p2os_teleop',
        executable='p2os_teleop',
        name='p2os_teleop',
        output='screen',
        emulate_tty=True,
        arguments=['--ros-args', '--log-level', log_level],
    )

    # Joy node for joystick input
    joy_node = Node(
        package='joy',
        executable='joy_node',
        name='joy_node',
        output='screen',
        emulate_tty=True,
        arguments=['--ros-args', '--log-level', log_level],
        parameters=[{
            'dev': joy_device,
            'deadzone': joy_deadzone,
            'autorepeat_rate': 0.0,  # Disabled for joy input
        }]
    )

    return LaunchDescription([
        declare_mock,
        declare_port,
        declare_joy_device,
        declare_joy_deadzone,
        declare_log_level,
        driver_launch,
        teleop_node,
        joy_node,
    ])
