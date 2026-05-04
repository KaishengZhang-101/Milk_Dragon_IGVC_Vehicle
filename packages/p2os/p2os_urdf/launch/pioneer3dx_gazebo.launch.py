from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare(package='p2os_urdf')

    robot_description = Command([
        FindExecutable(name='xacro'), ' ',
        PathJoinSubstitution([pkg_share, 'defs', 'pioneer3dx.xacro'])
    ])

    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description, 'publish_frequency': 30.0}]
    )

    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([FindPackageShare('gazebo_ros'), 'launch', 'empty_world.launch.py'])
        )
    )

    spawn_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_pioneer',
        output='screen',
        arguments=['-topic', '/robot_description', '-entity', 'robot_description', '-z', '0.1']
    )

    return LaunchDescription([
        rsp_node,
        gazebo_launch,
        spawn_node,
    ])
