"""Launch all WVN input providers on the robot.

Run this on the B2W robot:
  ros2 launch wild_visual_navigation_b2w b2w_robot.launch.py

Arguments:
  network_interface  Network interface for H264 multicast (default: eth0)
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    iface_arg = DeclareLaunchArgument(
        "network_interface", default_value="eth0",
        description="Network interface name for H264 UDP multicast (e.g. eth0, enp3s0)",
    )

    pkg_b2w_desc = get_package_share_directory("b2w_description")

    # Static TF tree: base_link → sensors + base_footprint
    tf_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_b2w_desc, "launch", "tf.launch.py")
        ),
    )

    # Camera: H264 UDP multicast → /camera/image_raw + /camera/camera_info
    camera_node = Node(
        package="b2w_camera",
        executable="b2w_camera_node",
        name="b2w_camera_node",
        output="screen",
        parameters=[{"network_interface": LaunchConfiguration("network_interface")}],
    )

    # State: lf/sportmodestate + /cmd_vel → robot_state + reference_twist + TF odom→base_link
    state_converter = Node(
        package="wild_visual_navigation_b2w",
        executable="b2w_state_converter",
        name="b2w_state_converter",
        output="screen",
    )

    # Relay: /api/sport/request Move() → /cmd_vel (for WVN reference_twist)
    vel_relay = Node(
        package="wild_visual_navigation_b2w",
        executable="b2w_vel_relay",
        name="b2w_vel_relay",
        output="screen",
    )

    return LaunchDescription([
        iface_arg,
        tf_launch,
        camera_node,
        state_converter,
        vel_relay,
    ])
