#!/usr/bin/env bash
set -e
source /opt/ros/humble/setup.bash
source "$HOME/.cache/luna_bot/session.env"
echo '--- ROS publishers (must be one each) ---'
for t in /cmd_vel /odom /clock; do ros2 topic info "$t" || true; done
echo '--- World and pose publishing ---'
gz topic -l | grep -E '/world/.*/(pose/info|stats)$' || true
echo '--- Rover pose samples (press Gazebo Pause first) ---'
for i in 1 2 3;do timeout 6 gz model -m luna_rover --pose || true;sleep 1;done
echo 'If the pose is constant while the image jumps, inspect Gazebo camera Follow/Track and GUI rendering; if pose jumps, send these outputs and session logs.'
