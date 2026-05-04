#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray

class DummyLanePub(Node):
    def __init__(self):
        super().__init__('dummy_lane_pub')
        self.pub = self.create_publisher(Float32MultiArray, '/lane_pixels_uv', 10)
        self.timer = self.create_timer(0.2, self.on_timer)  # 5 Hz
        self.get_logger().info('dummy_lane_pub started ✅ publishing /lane_pixels_uv')

    def on_timer(self):
        u = 320.0
        data = []
        for v in range(200, 461, 10):
            data += [u, float(v)]
        msg = Float32MultiArray()
        msg.data = data
        self.pub.publish(msg)

def main():
    rclpy.init()
    node = DummyLanePub()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

