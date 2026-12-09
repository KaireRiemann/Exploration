#!/usr/bin/env bash
# The default simulation platform is MARSIM.  See run_gazebo.sh for the baseline.
set -euo pipefail
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
exec "$SCRIPT_DIR/run_marsim.sh" "$@"
