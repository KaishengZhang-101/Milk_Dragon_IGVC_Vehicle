# lanes_bridge

Lane detection and bridge integration package for autonomous navigation.

## Overview

This package provides lane detection and autonomous navigation capabilities, including:
- Lane detection algorithms
- Vision-based path planning
- Navigation bridge interfaces
- Sensor data fusion for autonomous navigation

## Dependencies

- `rclpy` - ROS2 Python client library
- `sensor_msgs` - Standard sensor message types
- `vision_msgs` - Vision-specific message types (bounding boxes, classifications)
- `cv_bridge` - OpenCV to ROS message conversion
- `python3-numpy` - Numerical computing
- `message_filters` - Multi-topic message synchronization

## Installation

```bash
cd ~/milk_dragon_ws
colcon build --packages-select lanes_bridge
source install/setup.bash
```

## Usage

### Launch

Check for available launch files:

```bash
ros2 pkg list | grep lanes_bridge
# ros2 launch lanes_bridge [launch_file].launch.py
```

### Subscribes To

- Camera image topics
- LiDAR/sensor data topics
- Navigation goal topics (if applicable)

### Publishes

- Lane detection results
- Navigation path topics
- Debug visualization topics

## Configuration

Configuration parameters and launch arguments are documented in the launch files.

## Nodes

Current implementation includes:
- Lane detection pipeline (details in source code)

## Topics

### Subscriptions
Check the node source code for exact topic names and message types.

### Publications
Lane detection results and navigation outputs.

## Troubleshooting

### No Lane Detection
- Verify camera/sensor is publishing: `ros2 topic list`
- Check image quality and lighting conditions
- Review detection algorithm parameters
- Monitor: `ros2 topic echo /[lane_detection_topic]`

### Performance Issues
- Check image resolution impact
- Monitor CPU/GPU usage
- Verify message synchronization with `message_filters`

### Integration Issues
- Ensure vision_msgs is properly installed
- Check cv_bridge compatibility with OpenCV version
- Verify sensor calibration

## References

- [ROS2 Vision Capabilities](https://docs.ros.org/en/humble/Tutorials/Image-Processing.html)
- [vision_msgs Package](https://github.com/ros-perception/vision_msgs)
- [OpenCV Integration](https://wiki.ros.org/cv_bridge)

## Future Work

- [ ] Add lane tracking across frames
- [ ] Implement Kalman filtering for stability
- [ ] Add ROS2 launch file with parameters
- [ ] Documentation on lane model assumptions
- [ ] Unit tests for detection algorithms
- [ ] Integration with autonomous navigation stack

## Maintainer

Maintained by the MILK project team.
