cmake_minimum_required(VERSION 3.10)
project(yunhai_description)
find_package(ament_cmake REQUIRED)

# 安装资源目录
install(DIRECTORY
  urdf
  meshes
  config
  launch
  rviz
  DESTINATION share/${PROJECT_NAME}
)

# 关键：安装 package.xml，确保包被正确注册
install(FILES package.xml
  DESTINATION share/${PROJECT_NAME}
)

ament_package()