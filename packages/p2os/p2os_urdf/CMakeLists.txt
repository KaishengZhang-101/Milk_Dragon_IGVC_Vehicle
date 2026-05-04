cmake_minimum_required(VERSION 3.5)
project(p2os_urdf)

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)

add_executable(p2os_publisher src/publisher.cc)
ament_target_dependencies(p2os_publisher rclcpp sensor_msgs geometry_msgs)

add_executable(p2os_publisher_3at src/publisher3at.cc)
ament_target_dependencies(p2os_publisher_3at rclcpp sensor_msgs geometry_msgs)

add_executable(p2os_publisher_3dx src/publisher3dx.cc)
ament_target_dependencies(p2os_publisher_3dx rclcpp sensor_msgs geometry_msgs)

install(TARGETS p2os_publisher p2os_publisher_3at p2os_publisher_3dx
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY
  launch defs meshes models
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
