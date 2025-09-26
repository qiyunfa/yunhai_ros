#include <cstdio>
#include <rclcpp/rclcpp.hpp>
#include <moveit/move_group_interface/move_group_interface.h>
#include <yunhai_msgs/srv/move_to_pose.hpp>

using namespace std::chrono_literals;

class MoveItService : public rclcpp::Node
{
public:
    MoveItService() : Node("moveit_service_node")
    {
        // 创建服务
        service_ = create_service<yunhai_msgs::srv::MoveToPose>(
            "move_to_pose",
            std::bind(&MoveItService::handle_request, this,
                      std::placeholders::_1, std::placeholders::_2));

        // 使用定时器延迟初始化 MoveGroupInterface
        init_timer_ = this->create_wall_timer(
            0s, // 立即执行
            [this]()
            {
                // 初始化 MoveGroupInterface
                move_group_interface_ = std::make_shared<moveit::planning_interface::MoveGroupInterface>(
                    shared_from_this(), "robot600_group");

                RCLCPP_INFO(get_logger(), "MoveIt Service ready");
                init_timer_->cancel(); // 取消定时器
            });
    }

private:
    void handle_request(
        const std::shared_ptr<yunhai_msgs::srv::MoveToPose::Request> request,
        std::shared_ptr<yunhai_msgs::srv::MoveToPose::Response> response)
    {

        // 检查 MoveGroupInterface 是否已初始化
        if (!move_group_interface_)
        {
            RCLCPP_ERROR(get_logger(), "MoveGroupInterface not initialized");
            response->success = false;
            response->message = "MoveGroupInterface not initialized";
            return;
        }

        RCLCPP_INFO(get_logger(), "Received pose request: [%.2f, %.2f, %.2f]",
                    request->target_pose.position.x,
                    request->target_pose.position.y,
                    request->target_pose.position.z);

        // 设置目标位姿
        move_group_interface_->setPoseTarget(request->target_pose);

        // 创建运动规划
        moveit::planning_interface::MoveGroupInterface::Plan plan;
        bool success = (move_group_interface_->plan(plan) == moveit::core::MoveItErrorCode::SUCCESS);

        // 执行规划
        if (success)
        {
            moveit::core::MoveItErrorCode execute_result = move_group_interface_->execute(plan);
            success = (execute_result == moveit::core::MoveItErrorCode::SUCCESS);
        }

        // 设置响应
        response->success = success;
        response->message = success ? "Execution successful" : "Planning or execution failed";

        RCLCPP_INFO(get_logger(), "Service response: %s", response->message.c_str());
    }

    std::shared_ptr<moveit::planning_interface::MoveGroupInterface> move_group_interface_;
    rclcpp::Service<yunhai_msgs::srv::MoveToPose>::SharedPtr service_;
    rclcpp::TimerBase::SharedPtr init_timer_; // 初始化定时器
};

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<MoveItService>();
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}
// ros2 service call /move_to_pose yunhai_msgs/srv/MoveToPose "{target_pose: {position: {x: 0.2, y: 0.2, z: 0.6}}}"