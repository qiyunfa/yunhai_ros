
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ROS2 手眼标定节点
支持 eye-in-hand / eye-to-hand 两种模式
保存结果: json + yaml(可直接 ros2 run tf2_ros static_transform_publisher)
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Pose
import tf_transformations
import numpy as np
import cv2
import json
import datetime
import os
import sys
import termios
import tty
import time

# ---------- 工具函数 ----------
def clear_input_buffer():
    """清空终端输入缓存，避免残留回车"""
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)

def pose_to_homo(pose: Pose) -> np.ndarray:
    """geometry_msgs/Pose -> 4x4 np.ndarray"""
    q = [pose.orientation.x, pose.orientation.y,
         pose.orientation.z, pose.orientation.w]
    T = tf_transformations.quaternion_matrix(q)   # 4x4
    T[0, 3] = pose.position.x
    T[1, 3] = pose.position.y
    T[2, 3] = pose.position.z
    return T

def homo_to_pose(T: np.ndarray) -> Pose:
    """4x4 np.ndarray -> geometry_msgs/Pose"""
    pose = Pose()
    pose.position.x = T[0, 3]
    pose.position.y = T[1, 3]
    pose.position.z = T[2, 3]
    q = tf_transformations.quaternion_from_matrix(T)  # [x,y,z,w]
    pose.orientation.x = q[0]
    pose.orientation.y = q[1]
    pose.orientation.z = q[2]
    pose.orientation.w = q[3]
    return pose

def mkdir_p(path: str):
    if path == "" or path == "/":
        raise ValueError("非法路径")
    os.makedirs(path, exist_ok=True)

# ---------- 节点实现 ----------
class HandEyeCalibNode(Node):
    def __init__(self):
        super().__init__('handeye_calibration')

        # 参数声明
        self.declare_parameter('mode', 'eye_in_hand')           # eye_in_hand / eye_to_hand
        self.declare_parameter('min_num', 8)                    # 最少采集组数
        self.declare_parameter('robot_pose_topic', '/end_pose')  # 机械臂末端话题
        self.declare_parameter('marker_pose_topic', '/aruco_single/pose')  # 相机观测到标定板
        self.declare_parameter('result_save_path', './result')   # 保存目录

        self.mode = self.get_parameter('mode').value
        self.min_num = self.get_parameter('min_num').value
        self.robot_topic = self.get_parameter('robot_pose_topic').value
        self.marker_topic = self.get_parameter('marker_pose_topic').value
        self.save_dir = self.get_parameter('result_save_path').value

        # 打印参数
        self.get_logger().info(f'mode: {self.mode}')
        self.get_logger().info(f'min_num: {self.min_num}')
        self.get_logger().info(f'robot_topic: {self.robot_topic}')
        self.get_logger().info(f'marker_topic: {self.marker_topic}')
        self.get_logger().info(f'result_save_path: {self.save_dir}')

        # 数据缓存
        self.T_robot2base = []   # 机械臂末端 -> 机器人基座
        self.T_marker2cam = []   # 标定板 -> 相机

    # ==========================
    # 采集循环
    # ==========================
    def run(self):
        if self.mode not in ('eye_in_hand', 'eye_to_hand'):
            raise ValueError('mode 必须是 eye_in_hand 或 eye_to_hand')
        if self.min_num < 5:
            raise ValueError('min_num 至少为 5')

        count = 0
        while True:
            count += 1
            print(f'\n------- 第 {count} 次采集 -------')
            if count == 1:
                hint = '按回车采集；q 退出：'
            elif count <= self.min_num:
                hint = '按回车采集；d 回退；q 退出：'
            else:
                hint = '按回车采集；d 回退；c 计算并退出：'

            clear_input_buffer()
            key = input(hint).strip()
            if key == '':
                self.collect_one()
            elif key == 'd' and count > 1:
                self.T_robot2base.pop()
                self.T_marker2cam.pop()
                count -= 2
            elif key == 'c' and count > self.min_num:
                break
            elif key == 'q':
                self.get_logger().warn('用户主动退出')
                return
            else:
                print('无效输入')

        # 计算
        self.compute_and_save()

    # ==========================
    # 采集一组
    # ==========================
    def collect_one(self):
        self.get_logger().info('等待标定板 pose ...')
        msg_marker: PoseStamped = self.subscribe_one(self.marker_topic, PoseStamped)
        self.get_logger().info('等待机械臂末端 pose ...')
        msg_robot: Pose = self.subscribe_one(self.robot_topic, Pose)

        Tcm = pose_to_homo(msg_marker.pose)   # 标定板 -> 相机
        Tbr = pose_to_homo(msg_robot)         # 末端 -> 基座

        # eye-to-hand 需要取逆：得到 基座->末端
        if self.mode == 'eye_to_hand':
            Tbr = np.linalg.inv(Tbr)

        self.T_marker2cam.append(Tcm)
        self.T_robot2base.append(Tbr)
        self.get_logger().info('已采集第 {} 组'.format(len(self.T_robot2base)))

    # ==========================
    # 订阅一次消息
    # ==========================
    def subscribe_one(self, topic, msg_type):
        self.got_msg = False
        self.latest_msg = None

        sub = self.create_subscription(
            msg_type, topic, self._one_shot_cb, 1)
        while not self.got_msg:
            rclpy.spin_once(self, timeout_sec=0.05)
        self.destroy_subscription(sub)
        return self.latest_msg

    def _one_shot_cb(self, msg):
        self.got_msg = True
        self.latest_msg = msg

    # ==========================
    # 手眼标定 + 保存
    # ==========================
    def compute_and_save(self):
        self.get_logger().info('开始手眼标定 ...')

        # 提取 R, t
        R_gripper2base = [T[:3, :3] for T in self.T_robot2base]
        t_gripper2base = [T[:3, 3] for T in self.T_robot2base]
        R_target2cam = [T[:3, :3] for T in self.T_marker2cam]
        t_target2cam = [T[:3, 3] for T in self.T_marker2cam]

        # OpenCV 4.5+ 推荐接口
        R_cam2gripper, t_cam2gripper = cv2.calibrateHandEye(
            R_gripper2base, t_gripper2base,
            R_target2cam, t_target2cam,
            method=cv2.CALIB_HAND_EYE_TSAI)

        # 组装 4x4
        T_cam2gripper = np.eye(4)
        T_cam2gripper[:3, :3] = R_cam2gripper
        T_cam2gripper[:3, 3] = t_cam2gripper.squeeze()

        # 保存
        mkdir_p(self.save_dir)
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        json_path = os.path.join(self.save_dir, f'{timestamp}_handeye.json')
        yaml_path = os.path.join(self.save_dir, f'{timestamp}_handeye.yaml')

        # json
        result = {
            'mode': self.mode,
            'translation': T_cam2gripper[:3, 3].tolist(),
            'rotation_matrix': T_cam2gripper[:3, :3].tolist(),
            'quaternion': tf_transformations.quaternion_from_matrix(T_cam2gripper).tolist()
        }
        with open(json_path, 'w') as f:
            json.dump(result, f, indent=4)
        self.get_logger().info(f'已保存 json -> {json_path}')

        # yaml（可直接 ros2 run tf2_ros static_transform_publisher）
        q = result['quaternion']
        x, y, z = result['translation']
        yaml_txt = f"""# 手眼标定结果  {self.mode}
        # 复制下面一行运行即可发布 static tf
        # ros2 run tf2_ros static_transform_publisher {x} {y} {z} {q[0]} {q[1]} {q[2]} {q[3]} <parent> <child>
        translation: [{x}, {y}, {z}]
        quaternion: [{q[0]}, {q[1]}, {q[2]}, {q[3]}]
        """
        with open(yaml_path, 'w') as f:
            f.write(yaml_txt)
        self.get_logger().info(f'已保存 yaml -> {yaml_path}')
        print('\n' + yaml_txt)


# ---------- main ----------
def main():
    rclpy.init()
    node = HandEyeCalibNode()
    try:
        node.run()
    except KeyboardInterrupt:
        node.get_logger().info('用户中断')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()