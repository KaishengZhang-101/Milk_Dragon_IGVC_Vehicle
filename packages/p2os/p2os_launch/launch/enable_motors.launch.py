#!/usr/bin/env python3
"""
Enable motors on P2OS robot by publishing a single MotorState message.

Usage:
  ros2 launch p2os_launch enable_motors.launch.py
"""

from launch import LaunchDescription
from launch.actions import ExecuteProcess, LogInfo
import shutil


def generate_launch_description():
    """Generate launch description to enable motors with a single message."""
    
    # Use ros2 topic pub command to send one-off MotorState message
    # This publishes a single message to /cmd_motor_state with state=1 (motors enabled)
    
    actions = []
    
    # Check if ros2 command is available
    ros2_cmd = shutil.which('ros2')
    if ros2_cmd is None:
        actions.append(LogInfo(msg='ERROR: ros2 command not found in PATH'))
        return LaunchDescription(actions)
    
    actions.append(LogInfo(msg='Publishing MotorState message to /cmd_motor_state to enable motors'))
    
    # Publish once to /cmd_motor_state with state=1 (enable motors)
    # Message format: p2os_msgs/MotorState with field 'state' set to 1
    enable_cmd = ExecuteProcess(
        cmd=[ros2_cmd, 'topic', 'pub', '--once', '/cmd_motor_state', 'p2os_msgs/msg/MotorState', '{state: 1}'],
        output='screen',
        shell=False,
    )
    
    actions.append(enable_cmd)
    
    return LaunchDescription(actions)
