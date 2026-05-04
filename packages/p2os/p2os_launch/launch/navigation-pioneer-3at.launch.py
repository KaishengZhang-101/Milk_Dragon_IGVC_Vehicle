import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, LogInfo, DeclareLaunchArgument, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    declare_mock = DeclareLaunchArgument('mock_hardware', default_value='true')

    p2os_launch_dir = get_package_share_directory('p2os_launch')
    amcl_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'amcl.launch.py')),
        launch_arguments={'mock_hardware': 'true'}.items(),
    )

    move_base_exec = '/opt/ros/humble/lib/move_base/move_base'

    # param files used by original launch
    param_files = [
        os.path.join(p2os_launch_dir, 'costmap_common_params_p3at.yaml'),
        os.path.join(p2os_launch_dir, 'costmap_common_params_p3at.yaml'),
        os.path.join(p2os_launch_dir, 'local_costmap_params.yaml'),
        os.path.join(p2os_launch_dir, 'global_costmap_params.yaml'),
        os.path.join(p2os_launch_dir, 'base_local_planner_params.yaml'),
    ]

    actions = [declare_mock, amcl_launch]

    if os.path.exists(move_base_exec):
        cmd = [move_base_exec]
        # pass params files to move_base if present (ROS2-style params file)
        for f in param_files:
            if os.path.exists(f):
                cmd += ['--ros-args', '--params-file', f]
        actions.append(ExecuteProcess(cmd=cmd, output='screen'))
    else:
        actions.append(LogInfo(msg=[f'move_base executable not found at {move_base_exec}, skipping move_base startup']))

    return LaunchDescription(actions)
