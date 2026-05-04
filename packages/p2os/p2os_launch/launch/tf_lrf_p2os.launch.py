from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    p2os_launch_dir = get_package_share_directory('p2os_launch')

    tf_base = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'tf_base_link_to_laser.launch.py'))
    )

    hokuyo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'hokuyo.launch.py'))
    )

    return LaunchDescription([
        tf_base,
        hokuyo,
    ])
