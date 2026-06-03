"""Publish B2W static TF tree via robot_state_publisher (URDF)."""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory("b2w_description")
    urdf_path = os.path.join(pkg, "urdf", "b2w_description.urdf")

    with open(urdf_path, "r") as f:
        robot_desc = f.read()

    return LaunchDescription([
        # Publishes base_link → imu_link, f_oc_link, lidar_link, etc. from URDF
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="robot_state_publisher",
            parameters=[{"robot_description": robot_desc, "use_sim_time": False}],
            output="screen",
        ),
    ])
