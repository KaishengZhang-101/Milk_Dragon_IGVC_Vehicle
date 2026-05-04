import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, LogInfo
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    p2os_launch_dir = get_package_share_directory('p2os_launch')
    analyzers = os.path.join(p2os_launch_dir, 'diagnostics', 'p2os_analyzers.yaml')

    diag_exec = '/opt/ros/humble/lib/diagnostic_aggregator/aggregator_node'
    actions = []

    if os.path.exists(diag_exec):
        cmd = [diag_exec]
        if os.path.exists(analyzers):
            cmd += ['--ros-args', '--params-file', analyzers]
        actions.append(ExecuteProcess(cmd=cmd, output='screen'))
    else:
        actions.append(LogInfo(msg=[f'diagnostic_aggregator not found at {diag_exec}, skipping aggregator']))

    # robot_monitor
    robot_monitor_exec = '/opt/ros/humble/lib/robot_monitor/robot_monitor'
    if os.path.exists(robot_monitor_exec):
        actions.append(ExecuteProcess(cmd=[robot_monitor_exec], output='screen'))
    else:
        actions.append(LogInfo(msg=[f'robot_monitor not found at {robot_monitor_exec}, skipping robot_monitor']))

    return LaunchDescription(actions)
