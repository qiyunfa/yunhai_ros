#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# vim:fenc=utf-8
"""
@File    :   sdk_clamp.py
@Time    :   2025/10/10 09:56:52
@Author  :   StarCheng
@Version :   1.0
@Site    :   https://star-cheng.github.io/Blog/
"""
from .sdk_motor import HanPoseMotor
from rclpy.node import Node
import rclpy
import time


class YunhaiClamp(Node):
    def __init__(self):
        super().__init__("yunhai_clamp")
        self.motor = HanPoseMotor(can_path="./yunhai_ros/yunhai_robot/yunhai_robot/vendor/libECanVci.so.1")

    def init_motor(self):
        self.motor.connect_service()
        # 设置基本参数
        self.motor.set_microsteps(4000)  # 设置细分4000脉冲/转
        time.sleep(0.5)
        self.motor.set_current(3000)  # 设置电流3000mA
        time.sleep(0.5)


def main(args=None):
    rclpy.init(args=args)
    controller = YunhaiClamp()
    controller.init_motor()
    # 设置零点
    controller.motor.homing_mode()
    
    # 1 绝对位置抓取
    controller.motor.move_absolute(4000)
    time.sleep(5)
    
    # 2 相对位置抓取(注意此时会设置当前位置为零点)
    controller.motor.move_relative(-4000)  
    time.sleep(5)

    # 3 释放(注意此时会设置当前位置为零点)
    controller.motor.release(8000)
    time.sleep(5)

    # 4 抓取(注意此时会设置当前位置为零点)
    controller.motor.clamp(8000)
    time.sleep(5)

    # 5 停止
    controller.motor.quick_stop()

    rclpy.spin(controller)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
