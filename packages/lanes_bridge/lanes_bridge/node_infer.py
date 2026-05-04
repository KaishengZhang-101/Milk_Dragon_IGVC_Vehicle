# ~/milk_dragon_ws/src/lanes_bridge/lanes_bridge/node_infer.py
import time
import numpy as np
import cv2

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy

from sensor_msgs.msg import Image
from cv_bridge import CvBridge

from geometry_msgs.msg import Pose2D
from vision_msgs.msg import (
    Detection2DArray,
    Detection2D,
    BoundingBox2D,
    ObjectHypothesisWithPose,
)

class LaneInferNode(Node):
    def __init__(self):
        super().__init__('lane_infer')

        # 可参数化输入话题（默认 /camera/image_raw）
        self.declare_parameter('image_topic', '/camera/image_raw')
        image_topic = self.get_parameter('image_topic').get_parameter_value().string_value

        # 传感器 QoS：常见相机/仿真默认 BEST_EFFORT
        sensor_qos = QoSProfile(
            depth=10,
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            history=QoSHistoryPolicy.KEEP_LAST
        )

        self.sub = self.create_subscription(Image, image_topic, self.cb, sensor_qos)
        self.pub = self.create_publisher(Detection2DArray, '/lanes', 10)
        self.overlay_pub = self.create_publisher(Image, '/lanes/overlay', 10)

        self.bridge = CvBridge()
        self.frame_cnt = 0
        self._t_last = time.time()

        self.get_logger().info(f'lane_infer started. Subscribing: {image_topic}')

    # ======= 占位推理：先把闭环打通；后续替换为 CondLaneNet 前向 =======
    def run_model(self, img_bgr: np.ndarray):
        """
        输入：BGR 可视化图（彩色或由深度伪彩而来）
        输出：lines(list[ ((x1,y1),(x2,y2)), ... ]), scores(list[float])
        """
        h, w = img_bgr.shape[:2]
        x1, y1, x2, y2 = int(w*0.45), h-1, int(w*0.55), int(h*0.4)
        return [((x1, y1), (x2, y2))], [0.9]

    # ======= 回调：解码 + 推理 + 发布数据与叠图 =======
    def cb(self, msg: Image):
        # 兼容彩色与深度编码
        try:
            enc = (msg.encoding or '').lower()
            if enc in ('16uc1', 'mono16', '32fc1'):
                # 深度图：passthrough 读入，再做伪彩可视化
                depth = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough').astype(np.float32)

                # 处理无效深度，做简单归一化到 0..255
                valid = np.isfinite(depth) & (depth > 0)
                if np.any(valid):
                    dmin = float(np.percentile(depth[valid], 5))
                    dmax = float(np.percentile(depth[valid], 95))
                    if dmax <= dmin:  # 避免除零
                        dmax = dmin + 1.0
                    norm = np.clip((depth - dmin) / (dmax - dmin), 0, 1)
                else:
                    norm = np.zeros_like(depth, dtype=np.float32)

                gray8 = (norm * 255.0).astype(np.uint8)
                img_bgr = cv2.applyColorMap(gray8, cv2.COLORMAP_TURBO)
            else:
                # 彩色图：统一转 bgr8
                img_bgr = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().warn(f'cv_bridge decode failed: {e}')
            return

        # 简单 FPS 日志
        self.frame_cnt += 1
        if self.frame_cnt % 30 == 0:
            now = time.time()
            fps = 30.0 / max(1e-3, (now - self._t_last))
            self._t_last = now
            self.get_logger().info(f'recv frames: {self.frame_cnt}, ~{fps:.1f} FPS, enc={msg.encoding}')

        # 推理（占位）
        lines, scores = self.run_model(img_bgr)

        # 发布 Detection2DArray（用显式构造的 Pose2D 与 BoundingBox2D）
        out = Detection2DArray()
        out.header = msg.header

        for (p1, p2), sc in zip(lines, scores):
            xs = [float(p1[0]), float(p2[0])]
            ys = [float(p1[1]), float(p2[1])]

            center = Pose2D()
            center.x = (xs[0] + xs[1]) / 2.0
            center.y = (ys[0] + ys[1]) / 2.0
            center.theta = 0.0

            bbox = BoundingBox2D()
            bbox.center = center
            bbox.size_x = abs(xs[1] - xs[0]) + 1.0
            bbox.size_y = abs(ys[1] - ys[0]) + 1.0

            det = Detection2D()
            det.bbox = bbox

            hyp = ObjectHypothesisWithPose()
            hyp.hypothesis.class_id = "lane"
            hyp.hypothesis.score = float(sc)
            det.results.append(hyp)

            out.detections.append(det)

        self.pub.publish(out)

        # 发布叠加图（RViz 直观校验）
        overlay = img_bgr.copy()
        for (p1, p2) in lines:
            cv2.line(overlay, (int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1])), (0, 255, 0), 3)
        self.overlay_pub.publish(self.bridge.cv2_to_imgmsg(overlay, encoding='bgr8'))


def main():
    rclpy.init()
    rclpy.spin(LaneInferNode())
    rclpy.shutdown()


if __name__ == '__main__':
    main()
