from launch import LaunchDescription
from launch.actions import LogInfo, ExecuteProcess
import os


def generate_launch_description():
    # Try to run an installed amcl executable as a fallback for users who still have ROS1-like stacks
    amcl_exec = '/opt/ros/humble/lib/amcl/amcl'
    if os.path.exists(amcl_exec):
        return LaunchDescription([
            ExecuteProcess(cmd=[amcl_exec], output='screen')
        ])
    return LaunchDescription([
        LogInfo(msg=f'amcl not found at {amcl_exec}, skipping AMCL startup')
    ])
"""ROS2 wrapper launch for AMCL parameters from the original p2os XML.

This launch will attempt to start a system-installed `amcl` executable if
present under /opt/ros/humble. If not present, it will emit a log warning so
the rest of the ROS2 launch can continue (useful during progressive porting).
"""
import os

from launch import LaunchDescription
from launch.actions import LogInfo
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.actions import ExecuteProcess


def generate_launch_description():
    # Declare a no-op mock parameter so this launch can be composed with others
    declare_dummy = DeclareLaunchArgument('mock_hardware', default_value='true')

    amcl_exec = '/opt/ros/humble/lib/amcl/amcl'

    if os.path.exists(amcl_exec):
        amcl_proc = ExecuteProcess(cmd=[amcl_exec], output='screen')
        return LaunchDescription([declare_dummy, amcl_proc])
    else:
        return LaunchDescription([
            declare_dummy,
            LogInfo(msg=["amcl executable not found at ", amcl_exec, ", skipping AMCL startup"]),
        ])
