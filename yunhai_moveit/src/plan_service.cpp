#include <cstdio>
#include <rclcpp/rclcpp.hpp>
#include <moveit/move_group_interface/move_group_interface.h>
#include <yunhai_msgs/srv/move_to_pose.hpp>
#include <tf2_geometry_msgs/tf2_geometry_msgs.hpp>
#include <tf2/utils.h>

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
                try
                {
                    // 初始化 MoveGroupInterface
                    move_group_interface_ = std::make_shared<moveit::planning_interface::MoveGroupInterface>(
                        shared_from_this(), "robot600_group");

                    // 设置合理的规划参数
                    move_group_interface_->setPlanningTime(5.0);
                    move_group_interface_->setNumPlanningAttempts(5);
                    move_group_interface_->setMaxVelocityScalingFactor(0.5);
                    move_group_interface_->setMaxAccelerationScalingFactor(0.5);

                    // 设置工作空间约束（根据实际机器人调整）
                    // 注意：setWorkspace需要6个double参数
                    double minx = -1.0, miny = -1.0, minz = 0.1;
                    double maxx = 1.0, maxy = 1.0, maxz = 1.5;
                    move_group_interface_->setWorkspace(minx, miny, minz, maxx, maxy, maxz);

                    RCLCPP_INFO(get_logger(), "MoveIt Service ready");
                }
                catch (const std::exception &e)
                {
                    RCLCPP_FATAL(get_logger(), "Initialization failed: %s", e.what());
                }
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

        // 验证姿态四元数
        geometry_msgs::msg::PoseStamped target_pose;
        target_pose.header.frame_id = move_group_interface_->getPlanningFrame();
        target_pose.header.stamp = now();
        target_pose.pose = request->target_pose;

        // 检查四元数是否有效 - 使用tf2::getLength替代
        tf2::Quaternion quat;
        tf2::fromMsg(target_pose.pose.orientation, quat);
        double quat_length = quat.length();

        if (fabs(quat_length - 1.0) > 1e-3)
        {
            RCLCPP_WARN(get_logger(), "Invalid quaternion detected (norm=%.4f), using default orientation", quat_length);
            target_pose.pose.orientation.x = 0.0;
            target_pose.pose.orientation.y = 0.0;
            target_pose.pose.orientation.z = 0.0;
            target_pose.pose.orientation.w = 1.0;
        }

        // 设置目标位姿
        move_group_interface_->setPoseTarget(target_pose);

        // 创建运动规划
        moveit::planning_interface::MoveGroupInterface::Plan plan;
        moveit::core::MoveItErrorCode plan_result = move_group_interface_->plan(plan);
        bool success = (plan_result == moveit::core::MoveItErrorCode::SUCCESS);

        // 执行规划
        if (success)
        {
            moveit::core::MoveItErrorCode execute_result = move_group_interface_->execute(plan);
            success = (execute_result == moveit::core::MoveItErrorCode::SUCCESS);

            if (!success)
            {
                RCLCPP_ERROR(get_logger(), "Execution failed with error code: %d", execute_result.val);
            }
        }
        else
        {
            RCLCPP_ERROR(get_logger(), "Planning failed with error code: %d", plan_result.val);

            // 打印当前状态帮助调试
            auto current_pose = move_group_interface_->getCurrentPose();
            RCLCPP_INFO(get_logger(), "Current end effector pose: [%.2f, %.2f, %.2f]",
                        current_pose.pose.position.x,
                        current_pose.pose.position.y,
                        current_pose.pose.position.z);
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