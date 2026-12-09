#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
if [[ ! -f /opt/ros/noetic/setup.bash ]]; then
  exec docker exec -e BUILD_JOBS="${BUILD_JOBS:-2}" "${ROS_CONTAINER:-ros1_noetic}" bash /root/ws/Exploration/scripts/build.sh "$@"
fi
set +u
source /opt/ros/noetic/setup.bash
set -u
cd "$TASK_ROOT/deps/rotors_ws"
catkin_make -j"${BUILD_JOBS:-2}" -l"${BUILD_JOBS:-2}" -DCMAKE_BUILD_TYPE=Release -DPYTHON_EXECUTABLE=/usr/bin/python3 -DCMAKE_DISABLE_FIND_PACKAGE_mavlink=TRUE -DCMAKE_DISABLE_FIND_PACKAGE_Mavlink=TRUE -DMavlink_DIR=Mavlink_DIR-NOTFOUND
set +u
source devel/setup.bash
set -u
cd "$TASK_ROOT"
catkin_make -j"${BUILD_JOBS:-2}" -l"${BUILD_JOBS:-2}" -DCMAKE_BUILD_TYPE=Release -DPYTHON_EXECUTABLE=/usr/bin/python3 "$@"
