/*
 * teleop_base
 * Copyright (c) 2008, Willow Garage, Inc.
 * All rights reserved.
 * 
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions are met:
 * 
 *     * Redistributions of source code must retain the above copyright
 *       notice, this list of conditions and the following disclaimer.
 *     * Redistributions in binary form must reproduce the above copyright
 *       notice, this list of conditions and the following disclaimer in the
 *       documentation and/or other materials provided with the distribution.
 *     * Neither the name of the <ORGANIZATION> nor the names of its
 *       contributors may be used to endorse or promote products derived from
 *       this software without specific prior written permission.
 * 
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE
 * LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
 * CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
 * SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
 * CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
 * ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
 * POSSIBILITY OF SUCH DAMAGE.
 */

/*       modifications to teleop_base to work with p2os
 *       Copyright (C) 2010  Hunter Allen [allen286@purdue.edu], David Feil-Seifer [dfseifer@usc.edu], Edward T. Kaszubski [kaszubsk@usc.edu]
 *
 *       This program is free software; you can redistribute it and/or modify
 *      it under the terms of the GNU General Public License as published by
 *       the Free Software Foundation; either version 2 of the License, or
 *       (at your option) any later version.
 *       
 *       This program is distributed in the hope that it will be useful,
 *       but WITHOUT ANY WARRANTY; without even the implied warranty of
 *       MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *       GNU General Public License for more details.
 *       
 *       You should have received a copy of the GNU General Public License
 *       along with this program; if not, write to the Free Software
 *       Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
 *       MA 02110-1301, USA.
 */


#include <cstdlib>
#include <unistd.h>
#include <math.h>
#include <memory>
#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/joy.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <p2os_msgs/msg/motor_state.hpp>

class TeleopBase 
{
public:
    geometry_msgs::msg::Twist cmd, passthrough_cmd;
    double req_vx, req_vy, req_vw;
    double max_vx, max_vy, max_vw, max_vx_run, max_vy_run, max_vw_run;
    int axis_vx, axis_vy, axis_vw;
    int deadman_button, run_button;
    bool deadman_no_publish_;
    bool deadman_;
    bool running_;
    
    double last_recieved_joy_message_time_;
    double joy_msg_timeout_;

    std::shared_ptr<rclcpp::Node> node_;
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr vel_pub_;
    rclcpp::Publisher<p2os_msgs::msg::MotorState>::SharedPtr motor_pub_;
    rclcpp::Subscription<sensor_msgs::msg::Joy>::SharedPtr joy_sub_;
    rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr passthrough_sub_;
    rclcpp::TimerBase::SharedPtr motor_timer_;
    
    TeleopBase(std::shared_ptr<rclcpp::Node> node, bool deadman_no_publish = false) 
        : max_vx(0.6),
          max_vy(0.6),
          max_vw(0.8),
          max_vx_run(0.6),
          max_vy_run(0.6),
          max_vw_run(0.8),
          deadman_no_publish_(deadman_no_publish),
          running_(false),
          node_(node)
    {/** Constructor for the teleop base**/}
    
    void init()
    {
        cmd.linear.x = cmd.linear.y = cmd.angular.z = 0;
        node_->get_parameter_or("max_vx", max_vx, max_vx);
        node_->get_parameter_or("max_vy", max_vy, max_vy);
        node_->get_parameter_or("max_vw", max_vw, max_vw);
        
        // Set max speed while running
        node_->get_parameter_or("max_vx_run", max_vx_run, max_vx_run);
        node_->get_parameter_or("max_vy_run", max_vy_run, max_vy_run);
        node_->get_parameter_or("max_vw_run", max_vw_run, max_vw_run);
        
        node_->get_parameter_or("axis_vx", axis_vx, 1);
        node_->get_parameter_or("axis_vw", axis_vw, 0);
        node_->get_parameter_or("axis_vy", axis_vy, 2);
        
        node_->get_parameter_or("deadman_button", deadman_button, 5);
        node_->get_parameter_or("run_button", run_button, 4);
        
        double joy_msg_timeout;
        node_->get_parameter_or("joy_msg_timeout", joy_msg_timeout, -1.0); //default to no timeout
        if (joy_msg_timeout <= 0)
        {
            joy_msg_timeout_ = 9999999.0; // effectively no timeout
            RCLCPP_DEBUG(node_->get_logger(), "joy_msg_timeout <= 0 -> no timeout");
        }
        else
        {
            joy_msg_timeout_ = joy_msg_timeout;
            RCLCPP_DEBUG(node_->get_logger(), "joy_msg_timeout: %.3f", joy_msg_timeout_);
        }
        
        RCLCPP_DEBUG(node_->get_logger(), "max_vx: %.3f m/s", max_vx);
        RCLCPP_DEBUG(node_->get_logger(), "max_vy: %.3f m/s", max_vy);
        RCLCPP_DEBUG(node_->get_logger(), "max_vw: %.3f deg/s", max_vw*180.0/M_PI);
        
        RCLCPP_DEBUG(node_->get_logger(), "max_vx_run: %.3f m/s", max_vx_run);
        RCLCPP_DEBUG(node_->get_logger(), "max_vy_run: %.3f m/s", max_vy_run);
        RCLCPP_DEBUG(node_->get_logger(), "max_vw_run: %.3f deg/s", max_vw_run*180.0/M_PI);
        
        RCLCPP_DEBUG(node_->get_logger(), "axis_vx: %d", axis_vx);
        RCLCPP_DEBUG(node_->get_logger(), "axis_vy: %d", axis_vy);
        RCLCPP_DEBUG(node_->get_logger(), "axis_vw: %d", axis_vw);
        
        RCLCPP_INFO(node_->get_logger(), "deadman_button: %d", deadman_button);
        RCLCPP_INFO(node_->get_logger(), "run_button: %d", run_button);
        RCLCPP_DEBUG(node_->get_logger(), "joy_msg_timeout: %f", joy_msg_timeout_);
        
        vel_pub_ = node_->create_publisher<geometry_msgs::msg::Twist>("cmd_vel", 1);
        motor_pub_ = node_->create_publisher<p2os_msgs::msg::MotorState>("cmd_motor_state", 1);
        passthrough_sub_ = node_->create_subscription<geometry_msgs::msg::Twist>("des_vel", 10,
            std::bind(&TeleopBase::passthrough_cb, this, std::placeholders::_1));
        joy_sub_ = node_->create_subscription<sensor_msgs::msg::Joy>("joy", 10,
            std::bind(&TeleopBase::joy_cb, this, std::placeholders::_1));
        
        // Create timer to continuously publish motor state at 10 Hz
        motor_timer_ = node_->create_wall_timer(
            std::chrono::milliseconds(100),
            std::bind(&TeleopBase::publish_motor_state, this));
        
        RCLCPP_INFO(node_->get_logger(), "Motor state publisher timer started - publishing state=1 continuously");
    }
    
    ~TeleopBase() {}
    
    void passthrough_cb( const geometry_msgs::msg::Twist::SharedPtr pass_msg )
    {
        RCLCPP_DEBUG(node_->get_logger(), "passthrough_cmd: [%f,%f]", passthrough_cmd.linear.x, passthrough_cmd.angular.z );
        passthrough_cmd = *pass_msg;
    }
    
    void publish_motor_state()
    {
        p2os_msgs::msg::MotorState motor_msg;
        motor_msg.state = 1;
        motor_pub_->publish(motor_msg);
    }
    
    void joy_cb(const sensor_msgs::msg::Joy::SharedPtr joy_msg)
    {
        deadman_ = (((unsigned int)deadman_button < joy_msg->buttons.size()) && joy_msg->buttons[deadman_button]);
        RCLCPP_INFO(node_->get_logger(), "deadman_: %d", deadman_button);
        if (!deadman_)
            return;

        // Record this message receipt
        last_recieved_joy_message_time_ = node_->now().seconds();

        // Base
        running_ = (((unsigned int)run_button < joy_msg->buttons.size()) && joy_msg->buttons[run_button]);
        double vx = running_ ? max_vx_run : max_vx;
        double vy = running_ ? max_vy_run : max_vy;
        double vw = running_ ? max_vw_run : max_vw;

        if((axis_vx >= 0) && (((unsigned int)axis_vx) < joy_msg->axes.size()))
            req_vx = joy_msg->axes[axis_vx] * vx;
        else
            req_vx = 0.0;
        if((axis_vy >= 0) && (((unsigned int)axis_vy) < joy_msg->axes.size()))
            req_vy = joy_msg->axes[axis_vy] * vy;
        else
            req_vy = 0.0;
        if((axis_vw >= 0) && (((unsigned int)axis_vw) < joy_msg->axes.size()))
            req_vw = joy_msg->axes[axis_vw] * vw;
        else
            req_vw = 0.0;
    }
    
    void send_cmd_vel()
    {
        if (deadman_ && (node_->now().seconds() - last_recieved_joy_message_time_ < joy_msg_timeout_) && running_) {
            cmd.linear.x = req_vx;
            cmd.linear.y = req_vy;
            cmd.angular.z = req_vw;
            vel_pub_->publish(cmd);
            fprintf(stdout,"teleop_base:: %f, %f, %f\n",cmd.linear.x,cmd.linear.y,cmd.angular.z);
        } else {
            cmd = passthrough_cmd;
            if (!deadman_no_publish_)
                vel_pub_->publish(cmd); // Only publish if deadman_no_publish is enabled
        }
    }
};

int main(int argc, char ** argv)
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<rclcpp::Node>("teleop_base");

    bool no_publish = false;
    for(unsigned int x = 1; x < argc; ++x)
    {
        if(!strncmp(argv[x], "--deadman_no_publish", strlen("--deadman_no_publish")))
            no_publish = true;
    }

    // There's no reason for this to be 20 Hz pub speed... reducing to 10Hz
    rclcpp::Rate pub_rate(10);

    TeleopBase teleop_base(node, no_publish);
    teleop_base.init();

    while (rclcpp::ok())
    {
        rclcpp::spin_some(node);
        teleop_base.send_cmd_vel();
        pub_rate.sleep();
    }

    rclcpp::shutdown();
    return 0;
}
