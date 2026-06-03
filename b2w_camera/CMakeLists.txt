cmake_minimum_required(VERSION 3.8)
project(b2w_camera)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(cv_bridge REQUIRED)
find_package(OpenCV 4 REQUIRED)

# Camera node executable
add_executable(b2w_camera_node src/b2w_camera_node.cpp)

ament_target_dependencies(b2w_camera_node
  rclcpp
  sensor_msgs
  cv_bridge
)

target_link_libraries(b2w_camera_node ${OpenCV_LIBS})

install(TARGETS
  b2w_camera_node
  DESTINATION lib/${PROJECT_NAME}
)

# Install launch files
install(DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}/
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
