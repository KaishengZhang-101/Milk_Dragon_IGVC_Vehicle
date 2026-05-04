#!/usr/bin/env python3

import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from geometry_msgs.msg import Twist
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy


class EStopCmdGate(Node):
    def __init__(self):
        super().__init__('estop_cmd_gate')

        self.declare_parameter('input_cmd_topic', '/cmd_vel_in')
        self.declare_parameter('output_cmd_topic', '/cmd_vel')
        self.declare_parameter('estop_status_topic', '/estop_status')
        self.declare_parameter('hold_zero_rate_hz', 50.0)
        self.declare_parameter('cmd_timeout_sec', 0.25)
        self.declare_parameter('start_in_estop', True)
        self.declare_parameter('use_lane_valid_gate', True)
        self.declare_parameter('lane_valid_topic', '/lane_valid')
        self.declare_parameter('lane_valid_timeout_sec', 0.6)

        self.input_cmd_topic = self.get_parameter('input_cmd_topic').value
        self.output_cmd_topic = self.get_parameter('output_cmd_topic').value
        self.estop_status_topic = self.get_parameter('estop_status_topic').value
        self.hold_zero_rate_hz = float(self.get_parameter('hold_zero_rate_hz').value)
        self.cmd_timeout_sec = float(self.get_parameter('cmd_timeout_sec').value)
        self.estop_active = bool(self.get_parameter('start_in_estop').value)
        self.use_lane_valid_gate = bool(self.get_parameter('use_lane_valid_gate').value)
        self.lane_valid_topic = self.get_parameter('lane_valid_topic').value
        self.lane_valid_timeout_sec = float(self.get_parameter('lane_valid_timeout_sec').value)

        qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )

        self.pub = self.create_publisher(Twist, self.output_cmd_topic, qos)

        self.estop_sub = self.create_subscription(
            Bool, self.estop_status_topic, self.estop_cb, qos
        )

        self.cmd_sub = self.create_subscription(
            Twist, self.input_cmd_topic, self.cmd_cb, qos
        )

        self.lane_valid = False
        self.last_lane_valid_time = 0.0
        if self.use_lane_valid_gate:
            self.create_subscription(Bool, self.lane_valid_topic, self.lane_valid_cb, qos)

        self.last_cmd = Twist()
        self.last_cmd_time = 0.0
        self.last_forwarded_nonzero = False

        timer_period = 1.0 / max(self.hold_zero_rate_hz, 1.0)
        self.timer = self.create_timer(timer_period, self.control_loop)

        self.get_logger().warn(
            f'ESTOP CMD GATE started | in={self.input_cmd_topic} out={self.output_cmd_topic} '
            f'estop={self.estop_status_topic} start_in_estop={self.estop_active} '
            f'lane_gate={self.use_lane_valid_gate} lane_topic={self.lane_valid_topic}'
        )

        # 启动先打一拍零速，避免刚启动乱动
        self.publish_zero("startup")

    def estop_cb(self, msg: Bool):
        # 约定：True=正常, False=急停
        new_estop_active = (not msg.data)

        if new_estop_active != self.estop_active:
            self.estop_active = new_estop_active
            if self.estop_active:
                self.get_logger().error('E-STOP ACTIVE -> HARD ZERO OUTPUT')
                self.publish_zero("estop_activated")
            else:
                self.get_logger().warn('E-STOP RELEASED -> waiting for fresh cmd_vel_in')
                # 解除后不立刻恢复旧命令，等新鲜命令进来
                self.last_cmd_time = 0.0

    def cmd_cb(self, msg: Twist):
        self.last_cmd = msg
        self.last_cmd_time = time.time()

        # 非急停状态下，收到命令立即转发，减小延迟
        if (not self.estop_active) and self.lane_gate_ok(self.last_cmd_time):
            self.pub.publish(msg)
            self.last_forwarded_nonzero = self.is_nonzero(msg)

    def lane_valid_cb(self, msg: Bool):
        self.lane_valid = bool(msg.data)
        if self.lane_valid:
            self.last_lane_valid_time = time.time()

    def lane_gate_ok(self, now: float) -> bool:
        if not self.use_lane_valid_gate:
            return True

        if self.lane_valid:
            return True

        if self.last_lane_valid_time <= 0.0:
            return False

        return (now - self.last_lane_valid_time) <= self.lane_valid_timeout_sec

    def control_loop(self):
        now = time.time()

        if self.estop_active:
            # 急停时持续高频压零，覆盖所有残余速度命令
            self.publish_zero("estop_hold")
            return

        if not self.lane_gate_ok(now):
            self.publish_zero("lane_invalid")
            return

        # 非急停：如果太久没收到新命令，则自动输出零速
        if (now - self.last_cmd_time) > self.cmd_timeout_sec:
            self.publish_zero("cmd_timeout")
            return

        # 正常状态下，周期性重发最近一次命令
        self.pub.publish(self.last_cmd)
        self.last_forwarded_nonzero = self.is_nonzero(self.last_cmd)

    def publish_zero(self, reason=""):
        zero = Twist()
        self.pub.publish(zero)

    @staticmethod
    def is_nonzero(msg: Twist) -> bool:
        return any([
            abs(msg.linear.x) > 1e-6,
            abs(msg.linear.y) > 1e-6,
            abs(msg.linear.z) > 1e-6,
            abs(msg.angular.x) > 1e-6,
            abs(msg.angular.y) > 1e-6,
            abs(msg.angular.z) > 1e-6,
        ])


def main():
    rclpy.init()
    node = EStopCmdGate()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
