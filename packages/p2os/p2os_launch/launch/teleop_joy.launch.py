import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, LogInfo
 
def _flatten_and_stringify(cmd_list):
    out = []
    for item in cmd_list:
        if isinstance(item, (list, tuple)):
            for sub in item:
                out.append(str(sub))
        else:
            out.append(str(item))
    return out


def generate_launch_description():
    # teleop executable (workspace install)
    teleop_exec = '/home/nuc10/milk_dragon_ws/install/p2os_teleop/lib/p2os_teleop/p2os_teleop'

    actions = []

    if os.path.exists(teleop_exec):
        # pass parameters via ros2 args if the node supports them
        cmd = [
            teleop_exec,
            '--ros-args',
            '-p', 'axis_vx:=1',
            '-p', 'axis_vw:=2',
            '-p', 'axis_vy:=0',
            '-p', 'deadman_button:=5',
            '-p', 'run_button:=4',
            '--',
            '--ros-args',
            '--remap', '/des_vel:=/base_controller/command',
        ]
        actions.append(LogInfo(msg=f'p2os_teleop cmd -> {_flatten_and_stringify(cmd)}'))
        actions.append(ExecuteProcess(cmd=_flatten_and_stringify(cmd), output='screen'))
    else:
        actions.append(LogInfo(msg=f'p2os_teleop executable not found at {teleop_exec}, skipping teleop'))

    # system joy node
    joy_exec = '/opt/ros/humble/lib/joy/joy_node'
    if os.path.exists(joy_exec):
        actions.append(LogInfo(msg=f'joy cmd -> {_flatten_and_stringify([joy_exec])}'))
        actions.append(ExecuteProcess(cmd=_flatten_and_stringify([joy_exec]), output='screen'))
    else:
        actions.append(LogInfo(msg=f'joy_node not found at {joy_exec}, skipping joy node'))

    return LaunchDescription(actions)
