from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare(package='p2os_urdf')

    robot_description = Command([
        FindExecutable(name='xacro'), ' ',
        PathJoinSubstitution([pkg_share, 'defs', 'pioneer3at.xacro'])
    ])

    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description, 'publish_frequency': 30.0}]
    )

    p2os_pub = Node(
        package='p2os_urdf',
        executable='p2os_publisher_3at',
        name='p2os_publisher_3at',
        output='screen'
    )

    return LaunchDescription([
        rsp_node,
        p2os_pub,
    ])
