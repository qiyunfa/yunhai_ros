cmake_minimum_required(VERSION 3.22)
project(yunhai_moveit)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(moveit_core REQUIRED)
find_package(moveit_ros_planning REQUIRED)
find_package(moveit_ros_move_group REQUIRED)
find_package(moveit_ros_planning_interface REQUIRED)
find_package(yunhai_msgs REQUIRED)

ament_package()

if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/launch")
  install(
    DIRECTORY launch
    DESTINATION share/${PROJECT_NAME}
    PATTERN "setup_assistant.launch" EXCLUDE)
endif()

# #########################################################
# 添加可执行文件
add_executable(plan_service
  src/plan_service.cpp
)

# 链接依赖库 - 使用更通用的方式
target_link_libraries(plan_service
  ${rclcpp_LIBRARIES}
  ${moveit_ros_planning_interface_LIBRARIES}
  ${moveit_ros_move_group_LIBRARIES}
  ${moveit_core_LIBRARIES}
)

# 添加包含目录
target_include_directories(plan_service PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  ${rclcpp_INCLUDE_DIRS}
  ${moveit_ros_planning_interface_INCLUDE_DIRS}
  ${moveit_ros_move_group_INCLUDE_DIRS}
)

# 添加ROS2接口依赖
ament_target_dependencies(plan_service
  rclcpp
  moveit_core
  moveit_ros_planning
  moveit_ros_move_group
  moveit_ros_planning_interface
  yunhai_msgs
)

# 安装可执行文件
install(TARGETS plan_service
  DESTINATION lib/${PROJECT_NAME}
)

# #########################################################
install(DIRECTORY config DESTINATION share/${PROJECT_NAME})
install(FILES .setup_assistant DESTINATION share/${PROJECT_NAME})
