from launch import LaunchDescription
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare(package='p2os_urdf')

    robot_description = Command([
        FindExecutable(name='xacro'), ' ',
        PathJoinSubstitution([pkg_share, 'defs', 'pioneer3at.xacro'])
    ])

    # This launch is a small helper that evaluates the xacro and sets the robot_description
    return LaunchDescription([
        # robot_description is provided to other nodes via parameter substitution in other launches
    ])
