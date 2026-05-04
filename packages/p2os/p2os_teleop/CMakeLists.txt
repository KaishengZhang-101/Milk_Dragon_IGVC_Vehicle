
cmake_minimum_required(VERSION 3.5)
project(p2os_teleop)

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(p2os_msgs REQUIRED)

add_executable(p2os_teleop src/p2os_teleop.cc)
ament_target_dependencies(p2os_teleop rclcpp geometry_msgs sensor_msgs p2os_msgs)

install(TARGETS p2os_teleop
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
