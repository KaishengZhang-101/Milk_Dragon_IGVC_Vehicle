from launch import LaunchDescription
from launch.actions import LogInfo, ExecuteProcess
import os


def generate_launch_description():
    # Start slam_gmapping with the typical /scan argument if the gmapping executable is available.
    gmapping_exec = '/opt/ros/humble/lib/gmapping/slam_gmapping'
    if os.path.exists(gmapping_exec):
        return LaunchDescription([
            ExecuteProcess(cmd=[gmapping_exec, '/scan'], output='screen')
        ])
    return LaunchDescription([
        LogInfo(msg=f'slam_gmapping not found at {gmapping_exec}, skipping gmapping startup')
    ])
from launch import LaunchDescription
from launch.actions import LogInfo, ExecuteProcess
import os


def generate_launch_description():
    # Prefer system-install location for gmapping executable; if not present, skip gracefully
    exe_path = '/opt/ros/humble/lib/gmapping/slam_gmapping'

    if os.path.exists(exe_path):
        gmapping_proc = ExecuteProcess(
            cmd=[exe_path, '/scan'],
            output='screen'
        )
    else:
        gmapping_proc = LogInfo(msg=f'slam_gmapping not found at {exe_path}, skipping gmapping')

    return LaunchDescription([
        gmapping_proc,
    ])
"""ROS2 wrapper for gmapping (slam_gmapping) from the original XML.

Attempts to start system-installed slam_gmapping. If missing, it logs a
warning and continues so composed launches don't fail during progressive
migration.
"""
import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo
from launch.actions import ExecuteProcess


def generate_launch_description():
    declare_mock = DeclareLaunchArgument('mock_hardware', default_value='true')

    slam_gmapping = '/opt/ros/humble/lib/gmapping/slam_gmapping'

    if os.path.exists(slam_gmapping):
        proc = ExecuteProcess(cmd=[slam_gmapping, '/scan'], output='screen')
        return LaunchDescription([declare_mock, proc])
    else:
        return LaunchDescription([
            declare_mock,
            LogInfo(msg=["slam_gmapping not found at ", slam_gmapping, ", skipping gmapping"]),
        ])
