# P2OS - Pioneer Robot Driver for ROS2

Complete ROS2 driver stack for Pioneer 2 robots (P2AT, P3AT, P3DX, etc.) with integrated launch files and utilities.

## Package Overview

The p2os stack is organized into the following subpackages:

### **p2os_driver**
The core robot driver that interfaces with the P2OS/ARCOS robot controller via serial communication.
- Publishes: `/odom` (Odometry), `/joint_states`, robot sensor data
- Subscribes: `/cmd_vel` (velocity commands)
- Parameters: serial port, motor limits, PID gains, frame IDs

### **p2os_launch**
Comprehensive launch files for different robot configurations and use cases.

### **p2os_msgs**
Custom ROS2 message types specific to P2OS (e.g., `MotorState`, `GripperState`).

### **p2os_teleop**
Joystick teleoperation node for manual robot control with gamepad input.

### **p2os_urdf**
URDF models and joint state publishers for RViz visualization.

### **p2os_doc**
Documentation and configuration examples.

## Quick Start

### Installation

```bash
# Install system dependencies
sudo apt-get install ros-humble-joy ros-humble-teleop-twist-joy

# Build the workspace
cd ~/milk_dragon_ws
colcon build --packages-select p2os_driver p2os_launch p2os_msgs p2os_teleop p2os_urdf

# Source the workspace
source install/setup.bash
```

### Basic Usage

#### 1. Drive the Robot with a Joystick

```bash
# Connect gamepad to /dev/input/js0, then launch:
ros2 launch p2os_launch p2os_teleop_joy.launch.py

# With custom settings:
ros2 launch p2os_launch p2os_teleop_joy.launch.py \
  port:=/dev/pioneer \
  joy_device:=/dev/input/js1 \
  log_level:=debug
```

**Joystick Buttons:**
- **Deadman Button (default: button 5)**: Hold to enable movement
- **Run Button (default: button 4)**: Hold to increase max speed
- **Left Stick (axis 1)**: Forward/backward motion
- **Right Stick (axis 0)**: Turning left/right

#### 2. View Robot Odometry

```bash
ros2 launch p2os_launch p2os_driver.launch.py
ros2 echo /odom
```

#### 3. Mock Hardware Testing

```bash
# Test without robot hardware (publishes simulated data)
ros2 launch p2os_launch p2os_driver.launch.py mock_hardware:=true
```

#### 4. Enable Motors

```bash
# Send command to enable motors (after driver is running)
ros2 launch p2os_launch enable_motors.launch.py
```

#### 5. Navigation with SLAM

```bash
# Simultaneous Localization and Mapping with Hokuyo laser
ros2 launch p2os_launch gmapping_tf_lrf_p2os_teleop_joy.launch.py
```

#### 6. Navigation with AMCL

```bash
# Autonomous navigation using pre-built map
ros2 launch p2os_launch navigation_tf_lrf_p2os_teleop_joy.launch.py
```

## Launch File Parameters

### p2os_driver.launch.py

| Parameter | Default | Description |
|-----------|---------|-------------|
| `mock_hardware` | false | Run without real robot (for testing) |
| `port` | /dev/ttyUSB1 | Serial port device path |

**Example:**
```bash
ros2 launch p2os_launch p2os_driver.launch.py port:=/dev/pioneer mock_hardware:=false
```

### p2os_teleop_joy.launch.py

| Parameter | Default | Description |
|-----------|---------|-------------|
| `mock_hardware` | false | Run driver without real hardware |
| `port` | /dev/ttyUSB1 | Serial port for robot |
| `joy_device` | /dev/input/js0 | Joystick device path |
| `joy_deadzone` | 0.05 | Joystick deadzone (0.0-1.0) |
| `log_level` | info | Node logging level |

**Example:**
```bash
ros2 launch p2os_launch p2os_teleop_joy.launch.py \
  port:=/dev/pioneer \
  joy_device:=/dev/input/js1 \
  joy_deadzone:=0.08 \
  log_level:=info
```

### enable_motors.launch.py

Publishes a single `MotorState` message to enable motors on the robot.

**Example:**
```bash
# Start driver first
ros2 launch p2os_launch p2os_driver.launch.py &

# Wait a moment, then enable motors
sleep 2
ros2 launch p2os_launch enable_motors.launch.py
```

## Configuration

Robot-specific parameters are configured in `config/p2os_config.yaml`:

```yaml
p2os:
  ros__parameters:
    port: /dev/pioneer          # Serial port device
    desired_freq: 10            # Driver update frequency (Hz)
    motor_max_speed: 500        # Maximum motor speed
    motor_max_turnspeed: 100    # Maximum turn speed
    use_sonar: true             # Enable sonar sensors
    bumpstall: -1               # Bump safety mode
```

## Troubleshooting

### Serial Port Not Found
```bash
# List available serial ports
ls -la /dev/tty* /dev/ttyUSB* /dev/ttyACM*

# Check device permissions
sudo chmod 666 /dev/ttyUSB0  # temporary fix
sudo usermod -aG dialout $USER  # permanent fix (logout/login required)
```

### Joystick Not Detected
```bash
# List input devices
ls /dev/input/

# Check joystick is recognized
cat /proc/bus/input/devices | grep -A5 "Handlers"

# Test joystick reading
ros2 run joy joy_node
ros2 topic echo /joy
```

### Motor State Not Publishing
```bash
# Check motor state topic
ros2 topic echo /cmd_motor_state

# Verify p2os_teleop is running
ps aux | grep p2os_teleop
```

## Topics

### Published
- `/odom` - Robot odometry (Odometry)
- `/joint_states` - Joint encoder states (JointState)
- `/sonar` - Sonar range data (Range array)
- `/tf` - Coordinate transforms (TF2)
- `/cmd_motor_state` - Motor enable/disable state (MotorState)

### Subscribed
- `/cmd_vel` - Velocity commands (Twist)
- `/cmd_motor_state` - Motor control (MotorState)
- `/joy` - Joystick input (Joy)

## Known Issues

1. **Multiple joy devices**: Currently only supports one joystick. To use multiple, adjust `joy_device` parameter.
2. **Network connectivity**: TCP mode is available but not fully tested in ROS2 version.
3. **Sonar filtering**: Raw sonar data is published; consider using noise filters for navigation.

## Architecture Notes

### Motor State Publishing
The `p2os_teleop` node automatically publishes motor state at 10 Hz. The old `motor_state_publisher.py` script has been removed to eliminate redundancy.

### Launch File Improvements (ROS2)
- Removed hardcoded absolute paths
- Parameterized all device paths for portability
- Removed legacy ROS1 XML launch files (kept only Python versions)
- Added comprehensive launch parameter documentation

## Further Reading

- [ROS2 Pioneer Documentation](http://wiki.ros.org/p2os)
- [P2OS Configuration Guide](http://wiki.ros.org/p2os/Tutorials/P2OS%20Robot%20Configuration)
- [Advanced Navigation](http://wiki.ros.org/navigation)

## Contributing

To improve these launch files or drivers:

1. Test changes with `colcon build --packages-select p2os_*`
2. Verify with real hardware or mock_hardware mode
3. Update this README with any new features or parameters

## License

BSD (Original work: ActivMedia Robotics LLC, MobileRobots Inc., Brian Gerkey)

ROS2 Adaptation and improvements maintained by the community.
