from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    # ===== 串口参数 =====
    port_arg = DeclareLaunchArgument(
        'port', default_value='/dev/ttyACM0',
        description='Serial port for Arduino E-STOP device'
    )
    baudrate_arg = DeclareLaunchArgument(
        'baudrate', default_value='115200',
        description='Serial baudrate'
    )
    timeout_arg = DeclareLaunchArgument(
        'timeout', default_value='1.0',
        description='Serial timeout in seconds'
    )

    # ===== 通用参数 =====
    log_level_arg = DeclareLaunchArgument(
        'log_level', default_value='info',
        description='ROS log level'
    )
    estop_status_topic_arg = DeclareLaunchArgument(
        'estop_status_topic', default_value='/estop_status',
        description='E-STOP status topic'
    )
    start_in_estop_arg = DeclareLaunchArgument(
        'start_in_estop', default_value='true',
        description='Start with E-STOP active until safe state is confirmed'
    )

    # ===== safety_stop 参数 =====
    cmd_vel_topic_arg = DeclareLaunchArgument(
        'cmd_vel_topic', default_value='/cmd_vel',
        description='Velocity topic to force zero during E-STOP (to p2os)'
    )
    zero_rate_hz_arg = DeclareLaunchArgument(
        'zero_rate_hz', default_value='80.0',
        description='How fast to force zero Twist during E-STOP'
    )
    status_timeout_sec_arg = DeclareLaunchArgument(
        'status_timeout_sec', default_value='1.5',
        description='Fail-safe timeout for estop status'
    )
    release_grace_sec_arg = DeclareLaunchArgument(
        'release_grace_sec', default_value='0.2',
        description='Short extra zero-hold after release'
    )
    motor_state_topic_arg = DeclareLaunchArgument(
        'motor_state_topic', default_value='/cmd_motor_state',  # 原来是 /p2os/cmd_motor_state
        description='p2os motor enable topic'
    )
    # ===== cmd_gate 参数（新增）=====
    input_cmd_topic_arg = DeclareLaunchArgument(
        'input_cmd_topic', default_value='/cmd_vel_nav',
        description='Upstream cmd_vel from Nav2 / lane controller'
    )
    output_cmd_topic_arg = DeclareLaunchArgument(
        'output_cmd_topic', default_value='/cmd_vel',
        description='Downstream cmd_vel to p2os'
    )
    use_lane_valid_gate_arg = DeclareLaunchArgument(
        'use_lane_valid_gate', default_value='true',
        description='If true, gate cmd_vel by /lane_valid signal'
    )
    lane_valid_topic_arg = DeclareLaunchArgument(
        'lane_valid_topic', default_value='/lane_valid',
        description='Lane validity topic'
    )
    lane_valid_timeout_sec_arg = DeclareLaunchArgument(
        'lane_valid_timeout_sec', default_value='0.6',
        description='Seconds to hold lane-valid after last true'
    )

    # ===== 节点定义 =====

    estop_serial_bridge_node = Node(
        package='estop_pkg',
        executable='estop_serial_bridge',
        name='estop_serial_bridge',
        parameters=[{
            'port':     LaunchConfiguration('port'),
            'baudrate': LaunchConfiguration('baudrate'),
            'timeout':  LaunchConfiguration('timeout'),
        }],
        arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')],
        output='screen',
        emulate_tty=True,
    )

    estop_safety_stop_node = Node(
        package='estop_pkg',
        executable='estop_safety_stop',
        name='estop_safety_stop',
        parameters=[{
            'estop_status_topic': LaunchConfiguration('estop_status_topic'),
            'cmd_vel_topic':      LaunchConfiguration('cmd_vel_topic'),
            'zero_rate_hz':       LaunchConfiguration('zero_rate_hz'),
            'status_timeout_sec': LaunchConfiguration('status_timeout_sec'),
            'start_in_estop':     LaunchConfiguration('start_in_estop'),
            'release_grace_sec':  LaunchConfiguration('release_grace_sec'),
            'motor_state_topic':  LaunchConfiguration('motor_state_topic'),  # ← 新增
        }],
        arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')],
        output='screen',
        emulate_tty=True,
    )

    # ← 新增：cmd_gate 节点
    estop_cmd_gate_node = Node(
        package='estop_pkg',
        executable='estop_cmd_gate',
        name='estop_cmd_gate',
        parameters=[{
            'input_cmd_topic':    LaunchConfiguration('input_cmd_topic'),
            'output_cmd_topic':   LaunchConfiguration('output_cmd_topic'),
            'estop_status_topic': LaunchConfiguration('estop_status_topic'),
            'start_in_estop':     LaunchConfiguration('start_in_estop'),
            'hold_zero_rate_hz':  50.0,
            'cmd_timeout_sec':    0.25,
            'use_lane_valid_gate': LaunchConfiguration('use_lane_valid_gate'),
            'lane_valid_topic': LaunchConfiguration('lane_valid_topic'),
            'lane_valid_timeout_sec': LaunchConfiguration('lane_valid_timeout_sec'),
        }],
        arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')],
        output='screen',
        emulate_tty=True,
    )

    return LaunchDescription([
        # 参数
        port_arg,
        baudrate_arg,
        timeout_arg,
        log_level_arg,
        estop_status_topic_arg,
        start_in_estop_arg,
        cmd_vel_topic_arg,
        zero_rate_hz_arg,
        status_timeout_sec_arg,
        release_grace_sec_arg,
        motor_state_topic_arg,       # ← 新增
        input_cmd_topic_arg,         # ← 新增
        output_cmd_topic_arg,        # ← 新增
        use_lane_valid_gate_arg,
        lane_valid_topic_arg,
        lane_valid_timeout_sec_arg,
        # 节点
        estop_serial_bridge_node,
        estop_safety_stop_node,
        estop_cmd_gate_node,         # ← 新增
    ])
