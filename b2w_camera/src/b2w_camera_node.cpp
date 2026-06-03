#include <memory>
#include <string>
#include <cstdlib>

#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/image.hpp>
#include <sensor_msgs/msg/camera_info.hpp>
#include <cv_bridge/cv_bridge.h>
#include <opencv2/opencv.hpp>

// Estimated camera intrinsics — replace with calibration results before field use
constexpr int _W = 1280;
constexpr int _H = 720;
constexpr double _FX = 537.0;
constexpr double _FY = 677.0;
constexpr double _CX = 640.0;
constexpr double _CY = 360.0;

class B2WCameraNode : public rclcpp::Node {
public:
  B2WCameraNode() : Node("b2w_camera_node") {
    // Enable GStreamer debug output
    setenv("GST_DEBUG", "2", 1);

    // Declare and get parameter
    this->declare_parameter("network_interface", "eth0");
    std::string iface = this->get_parameter("network_interface").as_string();

    RCLCPP_INFO(this->get_logger(), "Network interface: %s", iface.c_str());

    // Create publishers
    img_pub_ = this->create_publisher<sensor_msgs::msg::Image>("/camera/image_raw", 5);
    info_pub_ = this->create_publisher<sensor_msgs::msg::CameraInfo>("/camera/camera_info", 5);

    // Build camera info message (static, only stamp changes)
    camera_info_ = build_camera_info();

    // Build GStreamer pipeline
    std::string pipeline = "udpsrc address=230.1.1.1 port=1720 multicast-iface=" + iface +
      " ! application/x-rtp,media=video,encoding-name=H264"
      " ! rtph264depay ! h264parse ! avdec_h264"
      " ! videoconvert ! video/x-raw,format=BGR"
      " ! appsink drop=1 sync=false";

    RCLCPP_INFO(this->get_logger(), "GStreamer pipeline: %s", pipeline.c_str());

    // Open video capture with GStreamer backend
    cap_.open(pipeline, cv::CAP_GSTREAMER);

    if (!cap_.isOpened()) {
      RCLCPP_ERROR(this->get_logger(),
        "GStreamer pipeline failed (iface=%s). "
        "Check that OpenCV was compiled with GStreamer support and the interface name is correct.",
        iface.c_str());
      return;
    }

    RCLCPP_INFO(this->get_logger(), "B2W camera ready: H264 GStreamer 15 Hz (iface=%s)", iface.c_str());

    // Create timer for 15 Hz
    timer_ = this->create_wall_timer(
      std::chrono::milliseconds(67),  // ~15 Hz (1000/15 ≈ 66.67ms)
      [this]() { this->grab_and_publish(); }
    );
  }

private:
  void grab_and_publish() {
    if (!cap_.isOpened()) {
      return;
    }

    cv::Mat frame;
    cap_.read(frame);

    if (frame.empty()) {
      // UDP packet loss is normal, just skip this frame
      return;
    }

    // Get current time
    rclcpp::Time now = this->now();

    // Convert CV Mat to ROS Image
    cv_bridge::CvImage cv_image;
    cv_image.encoding = sensor_msgs::image_encodings::BGR8;
    cv_image.image = frame;
    cv_image.header.stamp = now;
    cv_image.header.frame_id = "f_oc_link";

    img_pub_->publish(*cv_image.toImageMsg());

    // Publish camera info with same timestamp
    camera_info_.header.stamp = now;
    info_pub_->publish(camera_info_);
  }

  sensor_msgs::msg::CameraInfo build_camera_info() {
    sensor_msgs::msg::CameraInfo info;
    info.header.frame_id = "f_oc_link";
    info.width = _W;
    info.height = _H;
    info.distortion_model = "plumb_bob";
    info.d = {0.0, 0.0, 0.0, 0.0, 0.0};
    info.k = {_FX, 0.0, _CX, 0.0, _FY, _CY, 0.0, 0.0, 1.0};
    info.r = {1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0};
    info.p = {_FX, 0.0, _CX, 0.0, 0.0, _FY, _CY, 0.0, 0.0, 0.0, 1.0, 0.0};
    return info;
  }

  cv::VideoCapture cap_;
  rclcpp::TimerBase::SharedPtr timer_;
  rclcpp::Publisher<sensor_msgs::msg::Image>::SharedPtr img_pub_;
  rclcpp::Publisher<sensor_msgs::msg::CameraInfo>::SharedPtr info_pub_;
  sensor_msgs::msg::CameraInfo camera_info_;
};

int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<B2WCameraNode>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
