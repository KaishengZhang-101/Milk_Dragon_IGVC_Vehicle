"""ROS2 launch file to start p2os_driver (with optional mock_hardware) and a URDF publisher for testing.

This replaces the simple ROS1 launch that just started the p2os_driver node.
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from launch_ros.substitutions import FindPackageShare
import os
import yaml
from ament_index_python.packages import get_package_share_directory, PackageNotFoundError


def generate_launch_description():
    # Load default port from config file
    try:
        pkg_share = get_package_share_directory('p2os_launch')
        config_file = os.path.join(pkg_share, 'config', 'p2os_config.yaml')
        default_port = '/dev/ttyUSB1'  # Fallback default
        
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
                if config and 'p2os' in config and 'ros__parameters' in config['p2os']:
                    default_port = config['p2os']['ros__parameters'].get('port', default_port)
    except:
        default_port = '/dev/ttyUSB1'  # Fallback if anything fails
    
    mock_hw = LaunchConfiguration('mock_hardware')
    port = LaunchConfiguration('port')

    declare_mock = DeclareLaunchArgument(
        'mock_hardware', default_value='false', description='Run driver without real serial hardware')

    declare_port = DeclareLaunchArgument(
        'port', default_value=default_port, description='Serial port device for p2os')

    # p2os_driver node (reads parameter 'mock_hardware')
    # The driver executable constructs a node with the name "p2os" in
    # its source; ensure the launched node name matches so parameters
    # passed by the launch system are applied correctly.
    # For now pass a concrete boolean 'True' so the driver reliably runs
    # in mock mode during development. We keep the launch argument declared
    # so it can be extended later to perform proper string->bool conversion.
    driver_node = Node(
        package='p2os_driver',
        executable='p2os_driver',
        name='p2os',
        output='screen',
        # Pass launch-time configurations into the node parameters. These
        # are provided as substitutions (strings) but the node should accept
        # them or convert them as needed.
        parameters=[{'mock_hardware': mock_hw, 'port': port}],
    )

    # lightweight URDF joint_state publisher for visualization/testing
    # Try to launch via the package/executable lookup first. If the
    # p2os_urdf package isn't available in the ament index (e.g. when
    # running from this workspace without installing that package),
    # fall back to the local install path inside the workspace.
    try:
        # will raise PackageNotFoundError if not found
        get_package_share_directory('p2os_urdf')
        urdf_pub = Node(
            package='p2os_urdf',
            executable='p2os_publisher',
            name='p2os_urdf_publisher',
            output='screen',
        )
    except PackageNotFoundError:
        # Try to discover the workspace root by walking upward until we find
        # a 'src' directory (common workspace layout). If found, use the
        # workspace-local install path; otherwise fall through.
        cur = os.path.abspath(os.path.dirname(__file__))
        workspace_root = None
        while True:
            if os.path.isdir(os.path.join(cur, 'src')):
                workspace_root = cur
                break
            parent = os.path.dirname(cur)
            if parent == cur:
                break
            cur = parent
        candidate = None
        if workspace_root:
            candidate = os.path.join(workspace_root, 'install', 'p2os_urdf', 'lib', 'p2os_urdf', 'p2os_publisher')
        if os.path.exists(candidate):
            urdf_pub = ExecuteProcess(
                cmd=[candidate],
                output='screen',
            )
        else:
            # As a final fallback, attempt to start the packaged node; let
            # the launch system produce an informative error if it fails.
            urdf_pub = Node(
                package='p2os_urdf',
                executable='p2os_publisher',
                name='p2os_urdf_publisher',
                output='screen',
            )

    return LaunchDescription([
        declare_mock,
        declare_port,
        driver_node,
        urdf_pub,
    ])
