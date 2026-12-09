#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
if [[ ! -f /opt/ros/noetic/setup.bash ]]; then
  tty_flags=(-i)
  if [[ -t 0 && -t 1 ]]; then tty_flags=(-it); fi
  exec docker exec "${tty_flags[@]}" -e DIFF_ROS_PORT="${DIFF_ROS_PORT:-11331}" -e DIFF_GAZEBO_PORT="${DIFF_GAZEBO_PORT:-11351}" "${ROS_CONTAINER:-ros1_noetic}" bash /root/ws/Exploration/scripts/run_gazebo.sh "$@"
fi
set +u
source /opt/ros/noetic/setup.bash
source "$TASK_ROOT/deps/rotors_ws/devel/setup.bash"
source "$TASK_ROOT/devel/setup.bash"
set -u
export ROS_MASTER_URI="http://127.0.0.1:${DIFF_ROS_PORT:-11331}"
export GAZEBO_MASTER_URI="http://127.0.0.1:${DIFF_GAZEBO_PORT:-11351}"
export ROS_HOSTNAME=127.0.0.1
export ROS_LOG_DIR="$TASK_ROOT/results/Diff_Exploration/roslog"
python3 - <<'PY'
import os
import socket
from urllib.parse import urlparse
for variable in ('ROS_MASTER_URI', 'GAZEBO_MASTER_URI'):
    address = urlparse(os.environ[variable])
    with socket.socket() as probe:
        probe.settimeout(1)
        if probe.connect_ex((address.hostname, address.port)) == 0:
            raise SystemExit('%s is already in use: %s; stop that instance or choose another port.' % (variable, os.environ[variable]))
PY
mkdir -p "$ROS_LOG_DIR" "$TASK_ROOT/results/Diff_Exploration/maze4/3"
exec roslaunch -p "${DIFF_ROS_PORT:-11331}" diff_exploration diff_exploration_maze4.launch "$@"
