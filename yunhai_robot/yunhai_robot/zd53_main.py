from PyQt5.QtWidgets import QApplication
from .zd53_visual import MainWindow
import rclpy
import sys

def main():
    """主函数"""
    app = QApplication(sys.argv)

    # 初始化ROS
    if not rclpy.ok():
        rclpy.init(args=sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()