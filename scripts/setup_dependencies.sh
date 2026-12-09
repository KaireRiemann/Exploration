#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
if [[ ! -f /opt/ros/noetic/setup.bash ]]; then
  exec docker exec "${ROS_CONTAINER:-ros1_noetic}" bash /root/ws/Exploration/scripts/setup_dependencies.sh "$@"
fi
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
  git build-essential cmake libeigen3-dev \
  ros-noetic-joy ros-noetic-octomap-ros python3-wstool python3-catkin-tools \
  protobuf-compiler libgoogle-glog-dev libgflags-dev ros-noetic-control-toolbox \
  ros-noetic-mavros libzmqpp-dev ros-noetic-gazebo-ros-pkgs libgazebo11-dev \
  ros-noetic-xacro ros-noetic-cv-bridge ros-noetic-pcl-ros ros-noetic-rviz mesa-utils \
  ros-noetic-rosfmt libglew-dev libglfw3-dev libyaml-cpp-dev python3-numpy
python3 "$TASK_ROOT/scripts/fetch_dependencies.py"
set +u
source /opt/ros/noetic/setup.bash
set -u
rosdep check --from-paths "$TASK_ROOT/deps/rotors_ws/src" "$TASK_ROOT/src" --ignore-src --rosdistro noetic
