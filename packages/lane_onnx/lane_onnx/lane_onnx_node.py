#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import os
from ament_index_python.packages import get_package_share_directory
from sensor_msgs.msg import Image
from std_msgs.msg import Float32MultiArray
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

from cv_bridge import CvBridge
import cv2
import numpy as np

from .ultrafastLaneDetector import UltrafastLaneDetector, ModelType


class LaneOnnxNode(Node):
    def __init__(self):
        super().__init__('lane_onnx_node')

        # ---- parameters ----
        self.declare_parameter('model_path', 'models/lane.onnx')
        self.declare_parameter('model_type', 'tusimple')   # tusimple / culane
        self.declare_parameter('left_lane_idx', 1)
        self.declare_parameter('right_lane_idx', 2)
        self.declare_parameter('max_points_per_lane', 30)  # downsample
        self.declare_parameter('publish_hz', 10.0)

        model_path = self.get_parameter('model_path').value
        model_path = os.path.expanduser(str(model_path))

        if not os.path.isabs(model_path):
            share_dir = get_package_share_directory('lane_onnx')
            model_path = os.path.join(share_dir, model_path)

        if not os.path.isfile(model_path):
            self.get_logger().error(f"Model not found: {model_path}")
            raise FileNotFoundError(model_path)

        model_type_str = self.get_parameter('model_type').value
        self.L = int(self.get_parameter('left_lane_idx').value)
        self.R = int(self.get_parameter('right_lane_idx').value)
        self.max_pts = int(self.get_parameter('max_points_per_lane').value)

        model_type = ModelType.TUSIMPLE if model_type_str.lower() == 'tusimple' else ModelType.CULANE
        self.detector = UltrafastLaneDetector(model_path, model_type)

        self.bridge = CvBridge()

        # 发布总点、左点、右点
        self.pub = self.create_publisher(Float32MultiArray, '/lane_pixels_uv', 10)
        self.pub_left = self.create_publisher(Float32MultiArray, '/lane_left_pixels_uv', 10)
        self.pub_right = self.create_publisher(Float32MultiArray, '/lane_right_pixels_uv', 10)
        self.pub_debug_img = self.create_publisher(Image, '/lane_debug_image', 10)

        # self.sub = self.create_subscription(Image, '/image_raw', self.image_cb, 10)
        sensor_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=5
        )

        self.sub = self.create_subscription(
            Image,
            '/image_raw',
            self.image_cb,
            sensor_qos
        )

        self.latest_msg = None
        hz = float(self.get_parameter('publish_hz').value)
        self.timer = self.create_timer(1.0 / max(hz, 1.0), self.timer_cb)

        self.get_logger().info(
            f"lane_onnx_node started. model={model_path}, type={model_type_str}, L={self.L}, R={self.R}"
        )

    def image_cb(self, msg: Image):
        self.latest_msg = msg

    def timer_cb(self):
        if self.latest_msg is None:
            return

        msg = self.latest_msg
        self.latest_msg = None

        # ROS Image -> cv2 BGR
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().warn(f"cv_bridge failed: {e}")
            return

        H0, W0 = frame.shape[:2]

        # 模型输入尺寸
        cfgW, cfgH = int(self.detector.cfg.img_w), int(self.detector.cfg.img_h)

        # resize 到模型输入尺寸
        resized = cv2.resize(frame, (cfgW, cfgH), interpolation=cv2.INTER_AREA)

        # 运行检测
        vis = self.detector.detect_lanes(resized, draw_points=True)
        lanes_points = self.detector.lanes_points
        lanes_detected = self.detector.lanes_detected

        def take_points(lane_idx: int):
            if lane_idx < 0 or lane_idx >= len(lanes_detected) or not lanes_detected[lane_idx]:
                return []
            pts = lanes_points[lane_idx]
            if pts is None or len(pts) < 2:
                return []
            pts = np.asarray(pts, dtype=np.float32)

            # downsample，最多保留 self.max_pts 个点
            if len(pts) > self.max_pts:
                idx = np.linspace(0, len(pts) - 1, self.max_pts).astype(int)
                pts = pts[idx]
            return pts

        left = take_points(self.L)
        right = take_points(self.R)

        # 从模型坐标缩回原图坐标
        sx = float(W0) / float(cfgW)
        sy = float(H0) / float(cfgH)

        left_uv = []
        right_uv = []
        all_uv = []

        for (u, v) in left:
            uu = float(u * sx)
            vv = float(v * sy)
            left_uv.extend([uu, vv])
            all_uv.extend([uu, vv])

        for (u, v) in right:
            uu = float(u * sx)
            vv = float(v * sy)
            right_uv.extend([uu, vv])
            all_uv.extend([uu, vv])

        msg_left = Float32MultiArray()
        msg_left.data = left_uv
        self.pub_left.publish(msg_left)

        msg_right = Float32MultiArray()
        msg_right.data = right_uv
        self.pub_right.publish(msg_right)

        msg_all = Float32MultiArray()
        msg_all.data = all_uv
        self.pub.publish(msg_all)
        
        # 发布调试图像（模型检测结果）
        debug_img = cv2.resize(vis, (W0, H0), interpolation=cv2.INTER_LINEAR)
        debug_msg = self.bridge.cv2_to_imgmsg(debug_img, encoding='bgr8')
        debug_msg.header = msg.header
        self.pub_debug_img.publish(debug_msg)


def main():
    rclpy.init()
    node = LaneOnnxNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
