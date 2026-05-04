"""Launch teleop (joy) together with p2os_driver (mockable).

This is a ROS2 replacement for the original XML `p2os_teleop_joy.launch`.
"""
import os
import yaml

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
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
    except:
        default_port = '/dev/ttyUSB1'  # Fallback if anything fails
    
    mock_hw = LaunchConfiguration('mock_hardware')
    port = LaunchConfiguration('port')

    declare_mock = DeclareLaunchArgument('mock_hardware', default_value='false', description='Run driver without real serial hardware')
    declare_port = DeclareLaunchArgument('port', default_value=default_port, description='Serial port device for p2os')

    # include the driver launch
    p2os_launch_dir = get_package_share_directory('p2os_launch')
    driver_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'p2os_driver.launch.py')),
        launch_arguments={'mock_hardware': mock_hw, 'port': port}.items(),
    )

    p2os_launch_dir = get_package_share_directory('p2os_launch')
    teleop_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'teleop_joy.launch.py')),
    )



    return LaunchDescription([
        declare_mock,
        declare_port,
        driver_launch,
        teleop_launch
    ])
