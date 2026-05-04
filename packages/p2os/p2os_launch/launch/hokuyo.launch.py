from launch import LaunchDescription
from launch.actions import ExecuteProcess, LogInfo
from ament_index_python.packages import get_package_share_directory
import os
import yaml


def generate_launch_description():
    # Load default parameters from config file
    port = '/dev/ttyACM0'
    frame_id = 'laser'
    
    try:
        pkg_share = get_package_share_directory('p2os_launch')
        config_file = os.path.join(pkg_share, 'config', 'p2os_config.yaml')
        
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
                if config and 'hokuyo' in config and 'ros__parameters' in config['hokuyo']:
                    params = config['hokuyo']['ros__parameters']
                    port = params.get('port', port)
                    frame_id = params.get('frame_id', frame_id)
    except:
        pass

    # Prefer system-installed hokuyo_node if available
    exe_path = '/opt/ros/humble/lib/hokuyo_node/hokuyo_node'

    if os.path.exists(exe_path):
        # Pass parameters to the node
        cmd = [exe_path, '--ros-args', '-p', f'port:={port}', '-p', f'frame_id:={frame_id}']
        proc = ExecuteProcess(cmd=cmd, output='screen')
    else:
        proc = LogInfo(msg=f'hokuyo_node not found at {exe_path}, skipping hokuyo startup')

    return LaunchDescription([proc])
