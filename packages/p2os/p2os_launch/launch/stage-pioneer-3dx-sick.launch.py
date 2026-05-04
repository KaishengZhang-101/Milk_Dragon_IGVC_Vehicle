import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    p2os_launch_dir = get_package_share_directory('p2os_launch')
    p2os_urdf_dir = get_package_share_directory('p2os_urdf')

    urdf_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_urdf_dir, 'launch', 'pioneer3dx_urdf.launch.py'))
    )

    world_file = os.path.join(p2os_launch_dir, 'launch', 'stage-worlds', 'pioneer3dx-sick.world')

    # Try common stageros executable locations
    stageros_paths = [
        '/usr/bin/stageros',
        '/opt/ros/humble/lib/stage_ros/stageros',
    ]

    stageros_exec = None
    for p in stageros_paths:
        if os.path.exists(p):
            stageros_exec = p
            break

    actions = [urdf_launch]

    if stageros_exec:
        actions.append(ExecuteProcess(cmd=[stageros_exec, world_file], output='screen'))
    else:
        actions.append(LogInfo(msg=[f'stageros not found in {stageros_paths}, skipping stage start']))

    return LaunchDescription(actions)
