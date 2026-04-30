# Milk Dragon IGVC Vehicle Repository

This repository is the class vehicle-level GitHub submission for the Milk Dragon autonomous ground vehicle.

The repository supports the requirement:

> GitHub submission requirements – Class -- Create a repository for the vehicle.

## Vehicle System

The Milk Dragon vehicle is an IGVC-inspired autonomous ground vehicle using ROS 2, SLAM Toolbox, Nav2, Kinect RGB-D sensing, LiDAR, camera obstacle detection, lane perception, waypoint behavior, and emergency-stop safety control.

## Repository Organization

| Folder | Purpose | Requirement supported |
|---|---|---|
| `user_manuals/` | Markdown user manuals assigned for vehicle testing | 9a |
| `launch_files/` | Launch files and launch-order documentation required to operate the vehicle | 9b |
| `packages/` | ROS 2 packages or package archives required for vehicle operation | 9b |
| `workspace_archives/` | Complete workspace archives or source-workspace upload area for operating the vehicle | 9c |
| `config/` | Nav2, SLAM, sensor, and subsystem configuration files | 9b / 9c |
| `maps/` | Map files or mapping outputs used during testing | 9c |
| `rviz/` | RViz configurations for vehicle visualization and diagnostics | 9c |
| `docs/` | Group-level contribution notes, diagnostics, and supporting documentation | Group report support |

## Main Vehicle Subsystems

- Emergency stop and stack-light safety subsystem
- RGB-D obstacle detection and costmap input
- Lane perception, lane projection, and lane target generation
- Front-sector LiDAR filtering
- SLAM Toolbox mapping and frame support
- Nav2 planning, local costmap, and waypoint task execution
- Vehicle startup, diagnostics, and testing procedures

## Build Environment

- Ubuntu 22.04
- ROS 2 Humble
- Workspace name used during testing: `milk_dragon_ws`

## Team Contribution Summary

Boni Zhang, Boyi Zhang, and Kaisheng Zhang served as the primary subsystem contributors for the final integrated vehicle. Xianglei Dong contributed navigation support, and Heng Yan supported mapping and bring-up documentation.

This repository should be populated with the final vehicle manuals, code packages, launch files, configuration files, and workspace archives used to operate the robot.
