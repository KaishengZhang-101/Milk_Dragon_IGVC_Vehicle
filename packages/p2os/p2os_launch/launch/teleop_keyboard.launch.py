import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    p2os_launch_dir = get_package_share_directory('p2os_launch')

    # include pr2_teleop keyboard if available
    pr2_pkg_dir = None
    try:
        pr2_pkg_dir = get_package_share_directory('pr2_teleop')
    except Exception:
        pr2_pkg_dir = None

    actions = []

    if pr2_pkg_dir:
        actions.append(IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(pr2_pkg_dir, 'teleop_keyboard.launch.py'))
        ))
    else:
        actions.append(LogInfo(msg='pr2_teleop package not found; skipping keyboard teleop include'))

    # include workspace teleop_joy launch
    actions.append(IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'teleop_joy.launch.py'))
    ))

    # set parameters for keyboard teleop (if spawn node respects these params)
    # In ROS2, these would typically be provided to the node or via parameter files. We log them for now.
    actions.append(LogInfo(msg='teleop keyboard params: walk_vel=0.25, run_vel=0.5, yaw_rate=0.5, yaw_run_rate=0.75'))

    return LaunchDescription(actions)
