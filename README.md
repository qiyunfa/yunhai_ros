# yunhai 机械臂 ROS2(humble)

|UBUNTU|ROS|PYTHON|OPENCV|STATE|
|---|---|---|---|---|
|![ubuntu](https://img.shields.io/badge/Ubuntu-22.04-orange.svg)|![humble](https://img.shields.io/badge/ros-humble-blue.svg)|![python](https://img.shields.io/badge/python-3.10-blue.svg)|![opencv](https://img.shields.io/badge/opencv-4.5.0-blue.svg)|![Pass](https://img.shields.io/badge/Pass-green.svg)|

```shell
mkdir -p ~/yunhai_ws/src
cd ~/yunhai_ws/src
git clone git clone https://github.com/qiyunfa/yunhai_ros.git
```

|说明 |文档|
|---|---|
|摄像头标定|[yunhai_calibration README](yunhai_calibration/readme_cn.md)|

## 1 安装方法

### 1.1 安装依赖

```shell
# 1 python env requirements
pip3 install -r requirements.txt

# 2 nlopt
git clone https://github.com/Star-Cheng/nlopt.git
cd nlopt
mkdir build
cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr ..
make
sudo make install

# 3 tracikpy
sudo apt-get install swig -y
sudo apt-get install libeigen3-dev liborocos-kdl-dev libkdl-parser-dev liburdfdom-dev libnlopt-dev -y
git clone https://github.com/Star-Cheng/tracikpy.git
pip install tracikpy/

# 4 moveit
sudo apt update
sudo apt dist-upgrade
sudo apt install ros-humble-moveit ros-humble-moveit-setup-assistant -y
sudo apt install python3-colcon-common-extensions
sudo apt install python3-colcon-mixin
colcon mixin add default https://raw.githubusercontent.com/colcon/colcon-mixin-repository/master/index.yaml
colcon mixin update default
sudo apt install python3-vcstool
git clone https://github.com/ros-planning/moveit2_tutorials -b humble --depth 1
vcs import < moveit2_tutorials/moveit2_tutorials.repos
sudo apt update && rosdep install -r --from-paths . --ignore-src --rosdistro $ROS_DISTRO -y
sudo apt-get install python3-pip
sudo pip install rosdepc
sudo rosdepc init
rosdepc update
cd ..
colcon build --mixin release
echo "" >> ~/.bashrc && echo "source $(pwd)/install/setup.bash" >> ~/.bashrc
sudo apt install ros-humble-rmw-cyclonedds-cpp -y
ros2 launch moveit2_tutorials demo.launch.py rviz_config:=panda_moveit_config_demo_empty.rviz
```

编译

注意：需要提前安装moveit2环境，如果已经安装moveit2环境则可以跳过此项

## 2 快速使用

### 2.1 单机械臂

#### （1）启动控制节点

```shell
# 启动节点
ros2 run yunhai_robot zd53_main
```

如果只是单独启动了控制节点，没有启动rviz

`ros2 topic list`

```shell
/motor/joint_states # 机械臂状态
/end_pose # 机械臂末端位姿状态反馈，四元数
/motor/joint_states # 机械臂状态
```

`ros2 service list`

```shell
/run_all_motor #机械臂使能服务端
/pub_all_motor #机械臂发布关节角度
/stop_all #机械臂停止服务
```

#### （2）使能机械臂

```shell
# call 服务端
ros2 service call /run_all_motor std_srvs/srv/Trigger
```

#### （3）失能机械臂

```shell
# call 服务端
ros2 service call /stop_all std_srvs/srv/Trigger
```

#### （4）发布关节消息

注意，机械臂会抬起，请确保机械臂工作范围内无障碍

```shell
# call 服务端
ros2 service call /pub_all_motor std_srvs/srv/Trigger
```

### 2.2 moveit2

```shell
# moveit2控制
ros2 launch yunhai_moveit arm.launch.py
# 移动到指定位置
ros2 service call /move_to_pose yunhai_msgs/srv/MoveToPose "{target_pose: {position: {x: 0.2, y: 0.2, z: 0.6}}}"

```

### 2.3 yunhai 自定义消息

ros功能包`yunhai_msgs`

机械臂末端位姿控制，注意:有些奇异点无法到达

`MoveToPose.srv`

```shell
# 请求部分
geometry_msgs/Pose target_pose

---
# 响应部分
bool success
string message
```

## 3 注意事项

- 需要先激活can设备，并且设置正确的波特率，才可以读取机械臂消息或者控制机械臂
- 如果出现

  说明机械臂没有与can模块连通，检查绿色端子是否紧连，拔插can模块usb，重新上电机械臂，再激活can模块，然后尝试重新启动节点
