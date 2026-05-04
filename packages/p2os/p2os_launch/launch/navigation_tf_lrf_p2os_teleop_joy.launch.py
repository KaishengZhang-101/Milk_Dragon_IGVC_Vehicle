from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    p2os_launch_dir = get_package_share_directory('p2os_launch')

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'navigation.launch.py'))
    )

    tf_teleop = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'tf_lrf_p2os_teleop_joy.launch.py'))
    )

    return LaunchDescription([
        navigation,
        tf_teleop,
    ])
