#!/usr/bin/env python3

import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from geometry_msgs.msg import Twist
from p2os_msgs.msg import MotorState                          # ← 改这里
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy


class EStopSafetyStop(Node):
    def __init__(self):
        super().__init__('estop_safety_stop')

        self.declare_parameter('estop_status_topic', '/estop_status')
        self.declare_parameter('cmd_vel_topic', '/cmd_vel')
        self.declare_parameter('zero_rate_hz', 80.0)
        self.declare_parameter('status_timeout_sec', 1.5)
        self.declare_parameter('start_in_estop', True)
        self.declare_parameter('release_grace_sec', 0.2)
        self.declare_parameter('motor_state_topic', '/cmd_motor_state')

        self.estop_status_topic = self.get_parameter('estop_status_topic').value
        self.cmd_vel_topic      = self.get_parameter('cmd_vel_topic').value
        self.zero_rate_hz       = float(self.get_parameter('zero_rate_hz').value)
        self.status_timeout_sec = float(self.get_parameter('status_timeout_sec').value)
        self.estop_active       = bool(self.get_parameter('start_in_estop').value)
        self.release_grace_sec  = float(self.get_parameter('release_grace_sec').value)
        self.motor_state_topic  = self.get_parameter('motor_state_topic').value

        qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
        )

        self.pub = self.create_publisher(Twist, self.cmd_vel_topic, qos)

        # ← 改成 MotorState
        self.motor_pub = self.create_publisher(MotorState, self.motor_state_topic, 10)

        self.sub = self.create_subscription(
            Bool, self.estop_status_topic, self.estop_cb, qos
        )

        self.last_status_time  = 0.0
        self.last_release_time = 0.0
        self.last_logged_state = None

        timer_period = 1.0 / max(self.zero_rate_hz, 1.0)
        self.timer = self.create_timer(timer_period, self.control_loop)

        self.get_logger().warn(
            f'E-STOP SAFETY STOP started | estop={self.estop_status_topic} '
            f'cmd_vel={self.cmd_vel_topic} motor_state={self.motor_state_topic} '
            f'zero_rate_hz={self.zero_rate_hz} start_in_estop={self.estop_active}'
        )

        for _ in range(5):
            self.publish_zero()

        # 上电默认禁用电机
        self.set_motor_enable(False)

    def set_motor_enable(self, enable: bool):
        msg = MotorState()
        msg.state = 1 if enable else 0   # ← 1=使能 0=禁用
        self.motor_pub.publish(msg)
        self.get_logger().warn(f'Motor enable -> {enable} (state={msg.state})')

    def estop_cb(self, msg: Bool):
        self.last_status_time = time.time()
        new_estop_active = (not msg.data)

        if new_estop_active != self.estop_active:
            self.estop_active = new_estop_active

            if self.estop_active:
                self.get_logger().error('E-STOP ACTIVE -> FORCING ZERO + DISABLE MOTORS')
                self.set_motor_enable(False)
                for _ in range(5):
                    self.publish_zero()
            else:
                self.last_release_time = time.time()
                self.get_logger().warn('E-STOP RELEASED -> re-enable motors')
                self.set_motor_enable(True)

    def control_loop(self):
        now = time.time()

        if self.last_status_time > 0.0:
            if (now - self.last_status_time) > self.status_timeout_sec:
                if not self.estop_active:
                    self.get_logger().error(
                        f'E-STOP status timeout ({now - self.last_status_time:.2f}s) '
                        f'-> entering fail-safe stop'
                    )
                    self.set_motor_enable(False)
                self.estop_active = True

        if self.estop_active:
            self.publish_zero()
            return

        if self.last_release_time > 0.0 and \
                (now - self.last_release_time) < self.release_grace_sec:
            self.publish_zero()

    def publish_zero(self):
        zero = Twist()
        self.pub.publish(zero)


def main(args=None):
    rclpy.init(args=args)
    node = EStopSafetyStop()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
