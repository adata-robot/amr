cmake_minimum_required(VERSION 3.8)
project(amr_bringup)

if(CMAKE_COMPILER_ID STREQUAL "GNU")
  set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wall -Wextra -Wpedantic")
endif()

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(amr_robot_description REQUIRED)
find_package(nav2_bringup REQUIRED)
find_package(rclpy REQUIRED)
find_package(std_msgs REQUIRED)
find_package(robot_state_publisher REQUIRED)
find_package(rviz2 REQUIRED)
find_package(xacro REQUIRED)

install(DIRECTORY config launch maps models rviz worlds
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
cmake_minimum_required(VERSION 3.8)
project(amr_bringup)

if(CMAKE_COMPILER_ID STREQUAL "GNU")
  set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wall -Wextra -Wpedantic")
endif()

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(amr_robot_description REQUIRED)
find_package(nav2_bringup REQUIRED)
find_package(rclpy REQUIRED)
find_package(std_msgs REQUIRED)
find_package(robot_state_publisher REQUIRED)
find_package(rviz2 REQUIRED)
find_package(xacro REQUIRED)

install(DIRECTORY config launch maps rviz worlds
  DESTINATION share/${PROJECT_NAME}
)

ament_package()