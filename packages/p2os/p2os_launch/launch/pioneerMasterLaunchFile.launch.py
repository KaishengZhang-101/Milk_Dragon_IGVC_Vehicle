import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # declare arguments matching the original XML defaults
    args = [
        DeclareLaunchArgument('HokuyoLaser', default_value='1'),
        DeclareLaunchArgument('SICKLMSLaser', default_value='0'),
        DeclareLaunchArgument('P2OS_Driver', default_value='1'),
        DeclareLaunchArgument('KeyboardTeleop', default_value='1'),
        DeclareLaunchArgument('JoystickTeleop', default_value='0'),
        DeclareLaunchArgument('Transform', default_value='1'),
        DeclareLaunchArgument('Dashboard', default_value='0'),
        DeclareLaunchArgument('enableMotor', default_value='1'),
        DeclareLaunchArgument('mock_hardware', default_value='true'),
    ]

    p2os_launch_dir = None
    p2os_urdf_dir = None
    try:
        p2os_launch_dir = get_package_share_directory('p2os_launch')
    except Exception as e:
        # If package lookup fails, we still attempt to continue and report clearly
        p2os_launch_dir = os.path.join(os.getcwd(), 'src', 'p2os', 'p2os_launch', 'launch')

    try:
        p2os_urdf_dir = get_package_share_directory('p2os_urdf')
    except Exception:
        # Fallback to install path directly
        p2os_urdf_dir = '/home/dongray/igvc_ws/install/p2os_urdf/share/p2os_urdf'
        if not os.path.exists(p2os_urdf_dir):
            p2os_urdf_dir = os.path.join(os.getcwd(), 'src', 'p2os', 'p2os_urdf')

    pcs = []
    # P2OS driver include (wrapped to log errors at include-time)
    try:
        pcs.append(IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'p2os_driver.launch.py')),
            launch_arguments={'mock_hardware': LaunchConfiguration('mock_hardware')}.items()
        ))
    except Exception as e:
        pcs.append(LogInfo(msg=f'Failed to include p2os_driver.launch.py: {e}'))

    # Dashboard (optional)
    dashboard_exec = '/home/dongray/igvc_ws/install/p2os_dashboard/lib/p2os_dashboard/p2os_dashboard'
    if os.path.exists(dashboard_exec):
        pcs.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(dashboard_exec)))
    else:
        pcs.append(LogInfo(msg='p2os_dashboard not found, skipping'))

    # Keyboard teleop
    try:
        pcs.append(IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'teleop_keyboard.launch.py'))
        ))
    except Exception as e:
        pcs.append(LogInfo(msg=f'Failed to include teleop_keyboard.launch.py: {e}'))

    # Joystick teleop
    try:
        pcs.append(IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'teleop_joy.launch.py'))
        ))
    except Exception as e:
        pcs.append(LogInfo(msg=f'Failed to include teleop_joy.launch.py: {e}'))

    # Transform
    try:
        pcs.append(IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'tf_base_link_to_laser.launch.py'))
        ))
    except Exception as e:
        pcs.append(LogInfo(msg=f'Failed to include tf_base_link_to_laser.launch.py: {e}'))

    # Hokuyo and SICK
    try:
        pcs.append(IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'hokuyo.launch.py'))
        ))
    except Exception as e:
        pcs.append(LogInfo(msg=f'Failed to include hokuyo.launch.py: {e}'))
    try:
        pcs.append(IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(p2os_launch_dir, 'launch', 'sicklms.launch.py'))
        ))
    except Exception as e:
        pcs.append(LogInfo(msg=f'Failed to include sicklms.launch.py: {e}'))

    # URDF (include pioneer3dx from p2os_urdf package) - TEMPORARILY DISABLED
    #urdf_launch_path = os.path.join(p2os_urdf_dir, 'launch', 'pioneer3dx_urdf.launch.py')
    #if os.path.exists(urdf_launch_path):
    #    try:
    #        pcs.append(IncludeLaunchDescription(
    #            PythonLaunchDescriptionSource(urdf_launch_path)
    #        ))
    #    except Exception as e:
    #        pcs.append(LogInfo(msg=f'Failed to include pioneer3dx_urdf.launch.py: {e}'))
    #else:
    #    pcs.append(LogInfo(msg=f'pioneer3dx_urdf.launch.py not found at {urdf_launch_path}'))

    return LaunchDescription(args + pcs)
