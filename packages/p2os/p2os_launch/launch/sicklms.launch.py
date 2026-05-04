import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, LogInfo
from ament_index_python.packages import get_package_share_directory


import yaml

def generate_launch_description():
    # Load default parameters from config file
    port = '/dev/ttyUSB2'
    baud = '38400'
    
    try:
        pkg_share = get_package_share_directory('p2os_launch')
        config_file = os.path.join(pkg_share, 'config', 'p2os_config.yaml')
        
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
                if config and 'sicklms' in config and 'ros__parameters' in config['sicklms']:
                    params = config['sicklms']['ros__parameters']
                    port = params.get('port', port)
                    baud = str(params.get('baud', baud))
    except:
        pass

    sick_exec = '/opt/ros/humble/lib/sicktoolbox_wrapper/sicklms'
    actions = []

    if os.path.exists(sick_exec):
        actions.append(ExecuteProcess(cmd=[sick_exec, '--port', port, '--baud', baud], output='screen'))
    else:
        actions.append(LogInfo(msg=[f'sicklms executable not found at {sick_exec}, skipping sicklms startup']))

    return LaunchDescription(actions)
