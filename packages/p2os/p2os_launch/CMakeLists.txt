# ROS 2 launch package CMakeLists.txt
cmake_minimum_required(VERSION 3.5)
project(p2os_launch)

find_package(ament_cmake REQUIRED)

install(DIRECTORY 
   launch
   config
   DESTINATION share/${PROJECT_NAME}
 )

ament_package()
