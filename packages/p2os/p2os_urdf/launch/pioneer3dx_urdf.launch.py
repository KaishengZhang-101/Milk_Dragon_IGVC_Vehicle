from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    # Use a hardcoded URDF description for now (avoid xacro complexity)
    # In production, this would load and process the XACRO file
    # For mock development, we can use a minimal URDF or skip this entirely
    
    # Option 1: Skip robot_state_publisher if xacro is not available
    # Option 2: Start minimal dummy nodes
    # For now, return empty or just start p2os_publisher
    
    p2os_pub = Node(
        package='p2os_urdf',
        executable='p2os_publisher_3dx',
        name='p2os_publisher_3dx',
        output='screen'
    )

    return LaunchDescription([p2os_pub])
