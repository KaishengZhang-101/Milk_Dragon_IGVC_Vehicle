import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    ld_actions = []
    try:
        p2os_launch_dir = get_package_share_directory('p2os_launch')
    except Exception:
        p2os_launch_dir = os.path.join(os.getcwd(), 'src', 'p2os', 'p2os_launch', 'launch')

    def include_file(name):
        path = os.path.join(p2os_launch_dir, 'launch', name)
        ld_actions.append(LogInfo(msg=f'Including {name} from {path}'))
        if os.path.exists(path):
            ld_actions.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(path)))
        else:
            ld_actions.append(LogInfo(msg=f'{name} not found at {path}, skipping'))

    # include a small set in order
    include_file('p2os_driver.launch.py')
    include_file('teleop_keyboard.launch.py')
    include_file('teleop_joy.launch.py')
    include_file('tf_base_link_to_laser.launch.py')
    include_file('hokuyo.launch.py')
    include_file('sicklms.launch.py')
    include_file('pioneer3dx_urdf.launch.py')

    return LaunchDescription(ld_actions)
