from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    # Start a static_transform_publisher using the ROS2 long-form arguments
    # Original positional args: 0 0 0.1397 0 0 0 base_link laser 100
    # New style: use explicit flags and omit the trailing period value which is
    # not supported by the newer static_transform_publisher CLI.
    args = [
        '--x', '0',
        '--y', '0',
        '--z', '0.1397',
        '--roll', '0',
        '--pitch', '0',
        '--yaw', '0',
        '--frame-id', 'base_link',
        '--child-frame-id', 'laser',
    ]

    node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_link_to_laser',
        output='screen',
        arguments=args,
    )

    return LaunchDescription([node])
