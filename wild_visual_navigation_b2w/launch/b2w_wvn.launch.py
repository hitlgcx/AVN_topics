"""Launch WVN computation nodes on the local PC.

Prerequisites: b2w_robot.launch.py must already be running on the robot,
publishing /camera/image_raw, /camera/camera_info, /wild_visual_navigation_node/robot_state,
/wild_visual_navigation_node/reference_twist, and the TF tree.

Run on local PC:
  ros2 launch wild_visual_navigation_b2w b2w_wvn.launch.py
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    mode_arg = DeclareLaunchArgument(
        "mode", default_value="online",
        choices=["online", "debug", "extract_labels"],
        description="WVN mode: online=training, debug=training+viz, extract_labels=data collection",
    )

    camera_topics_json = (
        '{"camera": {"use_for_training": true, "name": "camera",'
        ' "image_topic": "/camera/image_raw",'
        ' "info_topic": "/camera/camera_info"}}'
    )

    feat_extractor = Node(
        package="wild_visual_navigation_ros2",
        executable="wvn_feature_extractor_node",
        name="wvn_feature_extractor_node",
        output="screen",
        parameters=[{
            "camera_topic":      "/camera/image_raw",
            "camera_info_topic": "/camera/camera_info",
        }],
    )

    learning = Node(
        package="wild_visual_navigation_ros2",
        executable="wvn_learning_node",
        name="wvn_learning_node",
        output="screen",
        parameters=[{
            "camera_topics_json":      camera_topics_json,
            "mode":                    LaunchConfiguration("mode"),
            "base_frame":              "base_link",
            "fixed_frame":             "odom",
            "min_samples_for_training": 5,
        }],
    )

    # Wait briefly for robot-side topics to be visible on the network
    wvn_delayed = TimerAction(period=3.0, actions=[feat_extractor, learning])

    return LaunchDescription([
        mode_arg,
        wvn_delayed,
    ])
