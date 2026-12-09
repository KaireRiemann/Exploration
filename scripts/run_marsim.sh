#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
if [[ ! -f /opt/ros/noetic/setup.bash ]]; then
  tty_flags=(-i)
  if [[ -t 0 && -t 1 ]]; then tty_flags=(-it); fi
  exec docker exec "${tty_flags[@]}" -e DIFF_ROS_PORT="${DIFF_ROS_PORT:-11341}" "${ROS_CONTAINER:-ros1_noetic}" bash /root/ws/Exploration/scripts/run_marsim.sh "$@"
fi
set +u
source /opt/ros/noetic/setup.bash
source "$TASK_ROOT/devel/setup.bash"
set -u
export ROS_MASTER_URI="http://127.0.0.1:${DIFF_ROS_PORT:-11341}"
export ROS_HOSTNAME=127.0.0.1
export ROS_LOG_DIR="$TASK_ROOT/results/Diff_Exploration/marsim/roslog"
export OMP_NUM_THREADS=2
python3 - <<'PY'
import os, socket
from urllib.parse import urlparse
address = urlparse(os.environ['ROS_MASTER_URI'])
with socket.socket() as probe:
    if probe.connect_ex((address.hostname, address.port)) == 0:
        raise SystemExit('ROS port is already in use: '+str(address.port))
PY
if [[ ! -f "$TASK_ROOT/src/Diff_Exploration/bringup/maps/maze4.pcd" ]]; then
  python3 "$TASK_ROOT/scripts/prepare_marsim_map.py"
fi
mkdir -p "$ROS_LOG_DIR" "$TASK_ROOT/results/Diff_Exploration/marsim/maze4/3"
exec roslaunch -p "${DIFF_ROS_PORT:-11341}" diff_exploration diff_exploration_marsim.launch "$@"
