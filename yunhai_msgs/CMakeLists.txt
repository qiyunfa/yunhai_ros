cmake_minimum_required(VERSION 3.8)
project(yunhai_msgs)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(geometry_msgs REQUIRED)
# --------------------自定义消息包 start--------------------
find_package(builtin_interfaces REQUIRED)
find_package(rosidl_default_generators REQUIRED)
# Cmake函数, 来自依赖 rosidl_default_generators 用于将msg等消息接口定义文件转换成库或者头文件
# 自定义msg消息和Service服务
rosidl_generate_interfaces(${PROJECT_NAME}
  "srv/MoveToPose.srv"
  DEPENDENCIES builtin_interfaces geometry_msgs
)
# 获取用于C++的消息类型支持目标（target），以便在你的ROS 2包中链接和使用生成的消息代码
rosidl_get_typesupport_target(cpp_typesupport_target ${PROJECT_NAME} "rosidl_typesupport_cpp")
# --------------------自定义消息包 end----------------------
if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
