#!/usr/bin/env python3
"""Read-only observation of the original three-UAV maze4 simulation."""
import argparse
import json
import math
import threading
import time
from pathlib import Path

import rospy
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Image
from std_msgs.msg import Float32
from exp_comm_msgs.msg import SwarmJobC
from swarm_exp_msgs.msg import LocalTraj


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--timeout', type=float, default=600)
    parser.add_argument('--output', default='/root/ws/Exploration/results/Diff_Exploration/verification.json')
    args = parser.parse_args()
    rospy.init_node('diff_exploration_verify', anonymous=True)
    lock = threading.RLock()
    start = time.monotonic()
    robots = {i: dict(odom_messages=0, depth_messages=0, trajectories=0,
                      observed_path_m=0., max_observed_speed_mps=0., position=None,
                      finish_received=False) for i in (1, 2, 3)}
    volumes = {i: [] for i in (0, 1, 2, 3)}
    jobs = {'sent': 0, 'received': 0}
    subs = []

    def odom(msg, robot):
        with lock:
            state = robots[robot]
            p, v = msg.pose.pose.position, msg.twist.twist.linear
            pos = [p.x, p.y, p.z]
            if state['position'] is not None:
                state['observed_path_m'] += math.sqrt(sum((a-b)**2 for a, b in zip(pos, state['position'])))
            state['position'] = pos
            state['odom_messages'] += 1
            state['max_observed_speed_mps'] = max(state['max_observed_speed_mps'], math.sqrt(v.x*v.x+v.y*v.y+v.z*v.z))

    def count(_msg, key):
        with lock:
            robots[key[0]][key[1]] += 1

    def volume(msg, robot):
        with lock:
            volumes[robot].append([round(time.monotonic()-start, 3), msg.data])

    def job(msg, direction):
        with lock:
            jobs[direction] += 1
            if direction == 'received' and msg.from_uav in robots and msg.JobState & 2:
                robots[msg.from_uav]['finish_received'] = True

    for i in robots:
        subs.append(rospy.Subscriber('/firefly%d/ground_truth/odometry' % i, Odometry, odom, i, queue_size=10))
        subs.append(rospy.Subscriber('/firefly%d/vi_sensor/camera_depth/depth/disparity' % i, Image, count, (i, 'depth_messages'), queue_size=1))
        subs.append(rospy.Subscriber('/Murder/Traj%d' % i, LocalTraj, count, (i, 'trajectories'), queue_size=10))
    for i in volumes:
        topic = '/ground_node' if i == 0 else '/murder_%d' % i
        subs.append(rospy.Subscriber(topic+'/block_map/stat_v', Float32, volume, i, queue_size=10))
    for direction, suffix in [('sent', 'send'), ('received', 'rec')]:
        subs.append(rospy.Subscriber('/Communication/job_'+suffix, SwarmJobC, job, direction, queue_size=100))
    last_print = 0
    finished_at = None
    passed = False
    while not rospy.is_shutdown() and time.monotonic()-start < args.timeout:
        with lock:
            elapsed = time.monotonic()-start
            complete = all(s['finish_received'] for s in robots.values())
            if complete and finished_at is None:
                finished_at = time.monotonic()
            if elapsed-last_print >= 20:
                print(json.dumps({'elapsed_s': round(elapsed, 1), 'robots': robots,
                                  'latest_volume_m3': {i: v[-1][1] if v else None for i, v in volumes.items()},
                                  'jobs': jobs}), flush=True)
                last_print = elapsed
            if finished_at is not None and time.monotonic()-finished_at >= 15:
                passed = (all(s['odom_messages'] > 100 and s['depth_messages'] > 10
                              and s['trajectories'] > 0 and s['observed_path_m'] > 5
                              for s in robots.values())
                          and jobs['received'] > 0
                          and all(len(v) > 1 and v[-1][1] > v[0][1] for v in volumes.values()))
                break
        time.sleep(.2)
    with lock:
        report = {'passed': passed, 'elapsed_s': time.monotonic()-start,
                  'robots': robots, 'jobs': jobs, 'volume_history_m3': volumes,
                  'note': 'Read-only observation; path/speed cover the observation window, not necessarily the full run. Finish is the upstream job bit; this does not certify collision-free flight or complete geometric coverage.'}
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2)+'\n')
    print('Verification %s: %s' % ('PASSED' if passed else 'INCOMPLETE', args.output), flush=True)
    raise SystemExit(0 if passed else 1)


if __name__ == '__main__':
    main()
