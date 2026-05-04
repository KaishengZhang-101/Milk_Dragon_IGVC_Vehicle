#!/usr/bin/env python3

"""
机器人导航演示脚本

这个脚本展示如何：
1. 订阅机器人状态（里程计、激光）
2. 发送速度命令使机器人移动
3. 进行简单的路径规划
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Pose2D
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
import math
import time


class RobotNavigationDemo(Node):
    """机器人导航演示类"""
    
    def __init__(self):
        super().__init__('robot_navigation_demo')
        
        # 发布速度命令
        self.vel_publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # 订阅里程计和激光数据
        self.odom_subscriber = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)
        self.laser_subscriber = self.create_subscription(
            LaserScan, '/scan', self.laser_callback, 10)
        
        # 存储机器人状态
        self.robot_x = 0.0
        self.robot_y = 0.0
        self.robot_theta = 0.0
        self.laser_data = None
        
        self.get_logger().info("🤖 机器人导航演示已启动")
        self.get_logger().info("可用命令：")
        self.get_logger().info("  1. move_forward(distance)  - 前进")
        self.get_logger().info("  2. rotate(angle)           - 旋转")
        self.get_logger().info("  3. square_path()           - 正方形路径")
        self.get_logger().info("  4. check_obstacles()       - 检查障碍物")

    def odom_callback(self, msg):
        """里程计回调 - 获取机器人位置"""
        self.robot_x = msg.pose.pose.position.x
        self.robot_y = msg.pose.pose.position.y
        
        # 从四元数获取偏航角
        from math import atan2, sin, cos
        q = msg.pose.pose.orientation
        self.robot_theta = atan2(2*(q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z))

    def laser_callback(self, msg):
        """激光回调 - 获取激光扫描数据"""
        self.laser_data = msg
        
        # 检查前方障碍物
        if msg.ranges:
            front_dist = msg.ranges[len(msg.ranges) // 2]
            if front_dist < 0.5:
                self.get_logger().warn(f"⚠️  前方有障碍物！距离: {front_dist:.2f}m")

    def publish_velocity(self, linear_x=0.0, angular_z=0.0, duration=1.0):
        """发送速度命令
        
        Args:
            linear_x: 线速度 (m/s)
            angular_z: 角速度 (rad/s)
            duration: 持续时间 (s)
        """
        twist = Twist()
        twist.linear.x = linear_x
        twist.angular.z = angular_z
        
        start_time = time.time()
        while (time.time() - start_time) < duration:
            self.vel_publisher.publish(twist)
            time.sleep(0.1)
        
        # 停止
        twist.linear.x = 0.0
        twist.angular.z = 0.0
        self.vel_publisher.publish(twist)
        time.sleep(0.5)

    def move_forward(self, distance, speed=0.3):
        """前进指定距离
        
        Args:
            distance: 距离 (m)
            speed: 速度 (m/s)
        """
        self.get_logger().info(f"📍 前进 {distance}m，速度 {speed}m/s")
        
        start_x = self.robot_x
        start_y = self.robot_y
        
        while True:
            current_dist = math.sqrt(
                (self.robot_x - start_x)**2 + 
                (self.robot_y - start_y)**2
            )
            
            if current_dist >= distance:
                break
            
            self.publish_velocity(linear_x=speed, duration=0.1)
        
        self.get_logger().info(f"✅ 前进完成，移动距离: {current_dist:.2f}m")

    def rotate(self, angle, angular_speed=0.5):
        """旋转指定角度
        
        Args:
            angle: 角度 (弧度)
            angular_speed: 角速度 (rad/s)
        """
        angle_deg = math.degrees(angle)
        self.get_logger().info(f"📍 旋转 {angle_deg:.1f}°，角速度 {angular_speed}rad/s")
        
        start_theta = self.robot_theta
        target_theta = start_theta + angle
        
        while True:
            angle_error = abs(self.robot_theta - target_theta)
            if angle_error < 0.05:  # 5°容差
                break
            
            # 选择旋转方向
            direction = 1 if angle > 0 else -1
            self.publish_velocity(angular_z=angular_speed * direction, duration=0.1)
        
        self.get_logger().info(f"✅ 旋转完成")

    def square_path(self):
        """执行正方形路径
        
        边长1米，演示前进+旋转的组合
        """
        self.get_logger().info("🏁 开始执行正方形路径...")
        
        side_length = 1.0
        angle_90 = math.pi / 2
        
        for i in range(4):
            self.get_logger().info(f"第 {i+1}/4 段")
            self.move_forward(side_length)
            time.sleep(1)
            self.rotate(angle_90)
            time.sleep(1)
        
        self.get_logger().info("✅ 正方形路径完成！")

    def check_obstacles(self):
        """检查周围障碍物"""
        if self.laser_data is None:
            self.get_logger().error("❌ 尚未接收到激光数据")
            return
        
        self.get_logger().info("🔍 检查周围障碍物...")
        
        ranges = self.laser_data.ranges
        min_dist = float('inf')
        min_angle = 0
        
        for i, dist in enumerate(ranges):
            if dist > 0 and dist < min_dist:
                min_dist = dist
                min_angle = i * self.laser_data.angle_increment
        
        angle_deg = math.degrees(min_angle)
        self.get_logger().info(f"最近的障碍物: {min_dist:.2f}m，方向: {angle_deg:.1f}°")
        
        # 检查各方向
        front = min(ranges[len(ranges)//4:3*len(ranges)//4]) if ranges else float('inf')
        left = min(ranges[3*len(ranges)//4:]) if ranges else float('inf')
        right = min(ranges[:len(ranges)//4]) if ranges else float('inf')
        
        self.get_logger().info(f"前方: {front:.2f}m, 左方: {left:.2f}m, 右方: {right:.2f}m")


def main():
    """主函数"""
    rclpy.init()
    
    demo = RobotNavigationDemo()
    
    # 等待订阅激活
    time.sleep(2)
    
    try:
        print("\n" + "="*50)
        print("🤖 机器人导航演示")
        print("="*50)
        print("\n选择操作：")
        print("1. 前进1米")
        print("2. 旋转90°")
        print("3. 执行正方形路径")
        print("4. 检查障碍物")
        print("q. 退出")
        print()
        
        while True:
            choice = input("请选择 (1-4 或 q): ").strip().lower()
            
            if choice == '1':
                demo.move_forward(1.0)
            elif choice == '2':
                demo.rotate(math.pi / 2)
            elif choice == '3':
                demo.square_path()
            elif choice == '4':
                demo.check_obstacles()
            elif choice == 'q':
                print("\n👋 退出演示")
                break
            else:
                print("❌ 无效选择，请重试")
            
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n👋 演示已中断")
    finally:
        demo.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
