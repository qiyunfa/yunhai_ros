import rclpy
from rclpy.node import Node
from moveit_msgs.srv import GetPositionIK
from geometry_msgs.msg import PoseStamped

class IKClient(Node):
    def __init__(self):
        super().__init__('ik_client')
        self.client = self.create_client(GetPositionIK, '/compute_ik')
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting...')

    def send_request(self, pose_stamped: PoseStamped) -> GetPositionIK.Response:
        request = GetPositionIK.Request()
        request.ik_request.group_name = "robot600_group"
        request.ik_request.robot_state = self.get_current_robot_state()
        request.ik_request.pose_stamped = pose_stamped
        request.ik_request.timeout.sec = 5
        future = self.client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        return future.result()

    def get_current_robot_state(self):
        from moveit_msgs.msg import RobotState
        return RobotState()

def main():
    rclpy.init()
    node = IKClient()
    pose = PoseStamped()
    pose.header.frame_id = "world"
    pose.pose.position.x = 0.2
    pose.pose.position.y = 0.2
    pose.pose.position.z = 0.6
    pose.pose.orientation.w = 1.0
    response = node.send_request(pose)
    if response.error_code.val == response.error_code.SUCCESS:
        print("IK Solution:", response.solution.joint_state.name)
        print("IK Solution:", response.solution.joint_state.position)
    else:
        print("IK Failed:", response.error_code.val)
    rclpy.shutdown()

if __name__ == '__main__':
    main()