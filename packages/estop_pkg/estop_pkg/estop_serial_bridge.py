#!/usr/bin/env python3

import time
import threading
from typing import Optional

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from geometry_msgs.msg import Twist
import serial


class EStopBridge(Node):
    def __init__(self):
        super().__init__('estop_serial_bridge')

        self.declare_parameter('port', '/dev/ttyACM0')
        self.declare_parameter('baudrate', 115200)
        self.declare_parameter('timeout', 1.0)
        self.declare_parameter('nav_timeout_sec', 5.0)  # 5秒内有cmd_vel_nav就算导航中

        self.port        = self.get_parameter('port').value
        self.baudrate    = self.get_parameter('baudrate').value
        self.timeout     = self.get_parameter('timeout').value
        self.nav_timeout = self.get_parameter('nav_timeout_sec').value

        self.pub = self.create_publisher(Bool, '/estop_status', 10)

        self.estop_normal      = False
        self.is_connected      = False
        self.serial_port: Optional[serial.Serial] = None
        self.read_thread: Optional[threading.Thread] = None
        self.stop_flag         = False

        self.last_nav_msg_time = 0.0
        self.last_sent_mode    = ''

        self.get_logger().info(
            f'E-STOP Bridge initialized. Port={self.port}, Baudrate={self.baudrate}'
        )

        self._connect_serial()

        # 订阅 /cmd_vel_nav，有消息就说明 Nav2 在导航
        self.create_subscription(
            Twist, '/cmd_vel_nav', self._nav_cmd_cb, 10
        )

        # 每 0.5s 发布 estop 状态心跳
        self.create_timer(0.5, self._publish_current_state)

        # 每 0.5s 检查导航状态并发指令给 Arduino
        self.create_timer(0.5, self._update_light_mode)

    # -------- 导航状态检测 --------
    def _nav_cmd_cb(self, msg: Twist):
        self.last_nav_msg_time = time.time()

    def _update_light_mode(self):
        if not self.is_connected or self.serial_port is None:
            return

        now = time.time()

        # 5秒内收到过 cmd_vel_nav 就算导航中
        is_navigating = (
            self.last_nav_msg_time > 0.0 and
            (now - self.last_nav_msg_time) < self.nav_timeout
        )

        mode = 'MODE:NAV' if is_navigating else 'MODE:IDLE'

        # 只在模式变化时发，避免刷屏
        if mode != self.last_sent_mode:
            self._send_serial(mode)
            self.last_sent_mode = mode
            self.get_logger().info(f'Light mode -> {mode}')

    def _send_serial(self, text: str):
        try:
            self.serial_port.write((text + '\n').encode('utf-8'))
        except Exception as e:
            self.get_logger().error(f'Serial write error: {e}')
            self.is_connected = False

    # -------- 串口连接 --------
    def _connect_serial(self):
        try:
            if self.serial_port is not None:
                self.serial_port.close()

            self.serial_port = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout,
                write_timeout=self.timeout,
            )

            self.is_connected = True
            self.get_logger().info(f'Opened {self.port} at {self.baudrate} baud')

            if self.read_thread is None or not self.read_thread.is_alive():
                self.stop_flag   = False
                self.read_thread = threading.Thread(
                    target=self._read_loop, daemon=True
                )
                self.read_thread.start()

        except Exception as e:
            self.is_connected = False
            self.get_logger().error(f'Failed to open serial port: {e}')

    # -------- estop 状态发布 --------
    def _publish_current_state(self):
        msg      = Bool()
        msg.data = self.estop_normal
        self.pub.publish(msg)

    # -------- 串口读循环 --------
    def _read_loop(self):
        buffer = ''

        while not self.stop_flag and self.serial_port is not None:
            try:
                if not self.is_connected:
                    time.sleep(0.1)
                    continue

                if self.serial_port.in_waiting > 0:
                    data    = self.serial_port.read(self.serial_port.in_waiting)
                    buffer += data.decode('utf-8', errors='replace')

                    while '\n' in buffer:
                        line, buffer = buffer.split('\n', 1)
                        line         = line.strip()

                        if not line:
                            continue

                        line_upper = line.upper()
                        self.get_logger().info(f'Serial RX: {line}')

                        if 'RED=ON' in line_upper:
                            self.estop_normal = False
                            self.get_logger().warn('RED=ON -> E-STOP ACTIVATED')
                            self._publish_current_state()

                        elif 'RED=OFF' in line_upper:
                            self.estop_normal = True
                            self.get_logger().info('RED=OFF -> E-STOP RELEASED')
                            self._publish_current_state()

                else:
                    time.sleep(0.01)

            except Exception as e:
                self.is_connected = False
                self.get_logger().error(f'Serial read error: {e}')
                time.sleep(0.5)

    def destroy_node(self):
        self.get_logger().info('Shutting down E-STOP bridge...')
        self.stop_flag = True
        if self.serial_port is not None:
            try:
                self.serial_port.close()
            except Exception:
                pass
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = EStopBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
