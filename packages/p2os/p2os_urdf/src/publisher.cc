/*
 * Software License Agreement (BSD License)
 *
 *  Hunter Allen <hunter.allen@vanderbilt.edu>
 *  All rights reserved.
 *
 *  Redistribution and use in source and binary forms, with or without
 *  modification, are permitted provided that the following conditions
 *  are met:
 *
 *   * Redistributions of source code must retain the above copyright
 *     notice, this list of conditions and the following disclaimer.
 *   * Redistributions in binary form must reproduce the above
 *     copyright notice, this list of conditions and the following
 *     disclaimer in the documentation and/or other materials provided
 *     with the distribution.
 *   * Neither the name of Willow Garage, Inc. nor the names of its
 *     contributors may be used to endorse or promote products derived
 *     from this software without specific prior written permission.
 *
 *  THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
 *  "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
 *  LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
 *  FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
 *  COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
 *  INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
 *  BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
 *  LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
 *  CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
 *  LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
 *  ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
 *  POSSIBILITY OF SUCH DAMAGE.
 */

#include <string>
#include <memory>
#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/joint_state.hpp>
#include <geometry_msgs/msg/transform_stamped.hpp>
//#include <tf2_ros/transform_broadcaster.h> // transform publishing currently unused
//#include <kdl_parser/kdl_parser.hpp>

int main( int argc, char* argv[] )
{
	rclcpp::init(argc, argv);
	auto node = std::make_shared<rclcpp::Node>("state_publisher");

	auto joint_state_publisher = node->create_publisher<sensor_msgs::msg::JointState>("joint_states", 10);

	// transform broadcaster is unused in original code; leaving out for now
	rclcpp::Rate loop_rate(30.0);

	// message declarations
	geometry_msgs::msg::TransformStamped odom_trans;
	sensor_msgs::msg::JointState joint_state;
    //odom_trans.header.frame_id = "base_link";
    //odom_trans.child_frame_id = "";

		while (rclcpp::ok())
		{
			// fill header stamp from rclcpp::Time (populate sec/nanosec)
			auto _now = node->now();
			auto _ns = _now.nanoseconds();
			joint_state.header.stamp.sec = static_cast<int32_t>(_ns / 1000000000ULL);
			joint_state.header.stamp.nanosec = static_cast<uint32_t>(_ns % 1000000000ULL);
  	joint_state.name.resize(6); //Pioneer has 6 joint state definitions. 
  	joint_state.position.resize(6);

  	joint_state.name[0] = "base_top_joint";
  	joint_state.position[0] = 0;

  	joint_state.name[1] = "base_swivel_joint";
  	joint_state.position[1] = 0;

  	joint_state.name[2] = "swivel_hubcap_joint";
  	joint_state.position[2] = 0;

  	joint_state.name[3] = "center_wheel_joint";
  	joint_state.position[3] = 0; 

  	joint_state.name[4] = "base_front_joint";
  	joint_state.position[4] = 0;

  	joint_state.name[5] = "base_back_joint";
  	joint_state.position[5] = 0;

    //odom_trans.header.stamp = ros::Time::now();
		// send the joint state information
		joint_state_publisher->publish(joint_state);

		// adjust loop each iteration.
		loop_rate.sleep();
	}

	rclcpp::shutdown();
	return 0;
}
