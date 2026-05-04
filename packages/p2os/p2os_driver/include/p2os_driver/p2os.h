/*
 *  P2OS for ROS
 *  Copyright (C) 2009
 *     David Feil-Seifer, Brian Gerkey, Kasper Stoy,
 *      Richard Vaughan, & Andrew Howard
 *  Copyright (C) 2017
 *     Open Source Robotics Foundation, inc.
 *
 *  This program is free software; you can redistribute it and/or modify
 *  it under the terms of the GNU General Public License as published by
 *  the Free Software Foundation; either version 2 of the License, or
 *  (at your option) any later version.
 *
 *  This program is distributed in the hope that it will be useful,
 *  but WITHOUT ANY WARRANTY; without even the implied warranty of
 *  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *  GNU General Public License for more details.
 *
 *  You should have received a copy of the GNU General Public License
 *  along with this program; if not, write to the Free Software
 *  Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA
 *
 */

#ifndef _P2OSDEVICE_H
#define _P2OSDEVICE_H

#include <pthread.h>
#include <sys/time.h>
#include <iostream>
#include <cstring>
#include <functional>
#include <memory>
#include <chrono>

#include <rclcpp/rclcpp.hpp>
#include <rcutils/logging_macros.h>
#include <p2os_driver/packet.h>
#include <p2os_driver/robot_params.h>

#include <p2os_msgs/msg/battery_state.hpp>
#include <p2os_msgs/msg/motor_state.hpp>
#include <p2os_msgs/msg/gripper_state.hpp>
#include <p2os_msgs/msg/sonar_array.hpp>
#include <p2os_msgs/msg/dio.hpp>
#include <p2os_msgs/msg/aio.hpp>
#include <p2os_msgs/msg/ptz_state.hpp>
#include <nav_msgs/msg/odometry.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <geometry_msgs/msg/transform_stamped.hpp>
#include <tf2_ros/transform_broadcaster.h>

// Data structure to hold robot data
typedef struct
{
  //! Battery state.
  p2os_msgs::msg::BatteryState batt;
  //! Motor state.
  p2os_msgs::msg::MotorState motors;
  //! Gripper state.
  p2os_msgs::msg::GripperState gripper;
  //! Sonar
  p2os_msgs::msg::SonarArray sonar;
  //! Digital In/Out
  p2os_msgs::msg::DIO dio;
  //! Analog In/Out
  p2os_msgs::msg::AIO aio;
  //! Transformed odometry frame.
  geometry_msgs::msg::TransformStamped odom_trans;
  //! Position data
  nav_msgs::msg::Odometry position;
} ros_p2os_data_t;

// this is here because we need the above typedef's before including it.
#include "sip.h"
#include "kinecalc.h"

#include "p2os_ptz.h"

class SIP;

class P2OSNode
{
  /*! \brief P2OS robot driver node.
   *
   *  This class contains, essentially, the main means of communication
   *  between the robot and ROS.
   */
public:
  P2OSNode(std::shared_ptr<rclcpp::Node> _node);
  virtual ~P2OSNode();

  // Enable a mock/hardware-less mode for runtime testing (creates SIP but
  // does not open serial ports). This is intended for development and tests.
  void EnableMockHardware(int param_idx = 0);

  //! Setup the robot for use. Communicates with the robot directly.
  int Setup();
  //! Prepare for shutdown.
  int Shutdown();

  int SendReceive(P2OSPacket* pkt, bool publish_data = true );

  void updateDiagnostics();

  void ResetRawPositions();
  void ToggleSonarPower(unsigned char val);
  void ToggleMotorPower(unsigned char val);
  void StandardSIPPutData(tf2::TimePoint & ts);

  void SendPulse (void);
  void check_and_set_vel();
  void cmdvel_cb(const std::shared_ptr<geometry_msgs::msg::Twist>);

  void check_and_set_motor_state();
  void cmdmotor_state(const std::shared_ptr<p2os_msgs::msg::MotorState>);

  void check_and_set_gripper_state();
  void gripperCallback(const std::shared_ptr<p2os_msgs::msg::GripperState> msg);
  const double & get_pulse() { return pulse; }

  //! Command Velocity subscriber
  geometry_msgs::msg::Twist cmdvel_;
  //! Motor state publisher
  p2os_msgs::msg::MotorState  cmdmotor_state_;
  //! Gripper state publisher
  p2os_msgs::msg::GripperState gripper_state_;
  //! sensor data container
  ros_p2os_data_t p2os_data;

protected:
  //! Node Handler used for publication of data.
  std::shared_ptr<rclcpp::Node> node;

  /* declare publishers */
  rclcpp::Publisher<p2os_msgs::msg::MotorState>::SharedPtr mstate_pub_;
  rclcpp::Publisher<p2os_msgs::msg::GripperState>::SharedPtr grip_state_pub_;
  rclcpp::Publisher<p2os_msgs::msg::PTZState>::SharedPtr ptz_state_pub_;
  rclcpp::Publisher<p2os_msgs::msg::SonarArray>::SharedPtr sonar_pub_;
  rclcpp::Publisher<p2os_msgs::msg::AIO>::SharedPtr aio_pub_;
  rclcpp::Publisher<p2os_msgs::msg::DIO>::SharedPtr dio_pub_;
  rclcpp::Publisher<nav_msgs::msg::Odometry>::SharedPtr pose_pub_;

  /* declare subscribers */
  rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr cmdvel_sub_;
  rclcpp::Subscription<p2os_msgs::msg::MotorState>::SharedPtr motor_sub_;
  rclcpp::Subscription<p2os_msgs::msg::GripperState>::SharedPtr gripper_sub_;
  rclcpp::Subscription<p2os_msgs::msg::PTZState>::SharedPtr ptz_cmd_sub_;

  /* declare transform broadcaster */
  std::shared_ptr<tf2_ros::TransformBroadcaster> odom_broadcaster;
  //! Frame id strings
  std::string odom_frame_id;
  std::string base_link_frame_id;

  // Time of last velocity command
  std::chrono::system_clock::time_point veltime;

  //! File descriptor for serial connection.
  int psos_fd;
  //! Host serial connection parameters
  std::string psos_serial_port;
  unsigned int serial_baud_;
  bool psos_use_tcp;
  std::string psos_tcp_host;
  int psos_tcp_port;
  int radio_modemp;
  int joystick;
  int direct_wheel_vel_control;
  int desired_freq;

  //! Motor parameters
  int motor_max_speed;
  int motor_max_turnspeed;
  int motor_max_trans_accel;
  int motor_max_trans_decel;
  int motor_max_rot_accel;
  int motor_max_rot_decel;

  //! PID parameters
  int rot_kp, rot_kv, rot_ki;
  int trans_kp, trans_kv, trans_ki;

  //! Bumper stall parameter
  int bumpstall;

  //! Pulse parameters
  double pulse, pulse_count;
  int pulse_count_since_last;

  //! Sonar parameters
  bool use_sonar_;

  // SIP packet handler
  SIP* sippacket;

  // Velocity tracking
  bool vel_dirty, motor_dirty, gripper_dirty_;

  P2OSPtz ptz_;
};

#endif
