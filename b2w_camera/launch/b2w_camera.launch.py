from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    network_interface_arg = DeclareLaunchArgument(
        'network_interface',
        default_value='eth0',
        description='Network interface for H264 UDP multicast'
    )

    b2w_camera_node = Node(
        package='b2w_camera',
        executable='b2w_camera_node',
        name='b2w_camera_node',
        output='screen',
        parameters=[{
            'network_interface': LaunchConfiguration('network_interface')
        }]
    )

    return LaunchDescription([
        network_interface_arg,
        b2w_camera_node
    ])
