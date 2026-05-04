from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, LogInfo, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.actions import ExecuteProcess
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    declare_mock = DeclareLaunchArgument('mock_hardware', default_value='true')

    p2os_launch_dir = get_package_share_directory('p2os_launch')
    amcl_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'amcl.launch.py')),
        launch_arguments={'mock_hardware': LaunchConfiguration('mock_hardware')}.items(),
    )

    move_base_exec = '/opt/ros/humble/lib/move_base/move_base'
    actions = [declare_mock, amcl_launch]

    if os.path.exists(move_base_exec):
        mb_proc = ExecuteProcess(cmd=[move_base_exec], output='screen')
        actions.append(mb_proc)
    else:
        actions.append(LogInfo(msg=["move_base executable not found at ", move_base_exec, ", skipping move_base startup"]))

    return LaunchDescription(actions)
