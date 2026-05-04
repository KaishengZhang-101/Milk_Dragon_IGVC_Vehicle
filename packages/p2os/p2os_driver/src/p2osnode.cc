/*
 *  P2OS for ROS
 *  Copyright (C) 2009
 *     Hunter Allen, David Feil-Seifer, Brian Gerkey, Kasper Stoy,
 *     Richard Vaughan, & Andrew Howard
 *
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

#include <iostream>

#include <rclcpp/rclcpp.hpp>
#include <p2os_driver/p2os.h>

int main(int argc, char** argv)
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<rclcpp::Node>("p2os");
    
        P2OSNode *p = new P2OSNode(node);

        // Allow running without actual hardware for development/testing by
        // setting the `mock_hardware` parameter to true. When true we do not
        // call Setup() (which opens the serial port) and instead create a SIP
        // handler so SendReceive becomes a no-op.
    // declare the parameter so parameters passed from launch files
    // (params-file) are properly recognized by the node
    node->declare_parameter("mock_hardware", false);
    bool mock_hw = false;
    node->get_parameter_or("mock_hardware", mock_hw, false);
        if(!mock_hw) {
            if(p->Setup())
            {
                    RCUTILS_LOG_ERROR("p2os setup failed...");
                    return -1;
            }
        } else {
            p->EnableMockHardware();
        }
    
    p->ResetRawPositions();
    
    auto lastTime = node->now();
    
    rclcpp::Rate rate(10); // 10 Hz main loop
    while(rclcpp::ok())
    {
        p->check_and_set_vel();
        p->check_and_set_motor_state();
        p->check_and_set_gripper_state();
        
        if(p->get_pulse() > 0)
        {
            auto currentTime = node->now();
            auto pulseInterval = currentTime - lastTime;
            if(pulseInterval.seconds() > p->get_pulse())
            { 
                RCUTILS_LOG_DEBUG("sending pulse");
                p->SendPulse();
                lastTime = currentTime;
            }
        }
        
        // Hack fix to get around the fact that if no commands are sent to the
        // robot via SendReceive, the driver will never read SIP packets and so
        // never send data back to clients. We need a better way of doing regular
        // checks of the serial port - peek in sendreceive, maybe? Because if there
        // is no data waiting this will sit around waiting until one comes
        p->SendReceive(NULL, true);
        p->updateDiagnostics();
        rclcpp::spin_some(node);
        rate.sleep();
    }
    
    if(!p->Shutdown())
    {
        RCUTILS_LOG_WARN("p2os shutdown failed... your robot might be heading for the wall?");
    }
    delete p; //delete pointer
    
    RCUTILS_LOG_INFO("Quitting...");
    rclcpp::shutdown();
    return 0;
}
