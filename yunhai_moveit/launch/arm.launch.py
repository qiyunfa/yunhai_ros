from launch import LaunchDescription
from launch_ros.substitutions import FindPackageShare
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import IncludeLaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node


def generate_launch_description():
    fishbot_description_launch = PathJoinSubstitution([FindPackageShare("yunhai_moveit"), "launch", "demo.launch.py"])

    return LaunchDescription(
        [
            IncludeLaunchDescription(PythonLaunchDescriptionSource(fishbot_description_launch)),
            Node(
                package="yunhai_moveit",
                executable="plan_service",
                name="plan_service",
                output="screen",
            ),
        ]
    )
