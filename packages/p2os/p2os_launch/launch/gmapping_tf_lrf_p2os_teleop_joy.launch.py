"""Composite launch that runs gmapping and the tf/teleop pipeline.

This replaces the XML `gmapping_tf_lrf_p2os_teleop_joy.launch` by including
the Python gmapping launch and the teleop composite. It propagates
`mock_hardware` so driver can run in mock mode during development.
"""
import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    declare_mock = DeclareLaunchArgument('mock_hardware', default_value='true')

    p2os_launch_dir = get_package_share_directory('p2os_launch')

    gmapping_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'gmapping.launch.py')),
        launch_arguments={'mock_hardware': LaunchConfiguration('mock_hardware')}.items(),
    )

    tf_teleop_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'p2os_teleop_joy.launch.py')),
        launch_arguments={'mock_hardware': LaunchConfiguration('mock_hardware')}.items(),
    )

    return LaunchDescription([
        declare_mock,
        gmapping_launch,
        tf_teleop_launch,
    ])
