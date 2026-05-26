cmake_minimum_required(VERSION 3.5)
project(amr_robot_description)

# find dependencies
find_package(ament_cmake REQUIRED)

# if(BUILD_TESTING)
#   find_package(ament_lint_auto REQUIRED)
#   ament_lint_auto_find_test_dependencies()
# endif()

install(DIRECTORY launch urdf meshes config robots
  DESTINATION share/${PROJECT_NAME}
)


ament_package()