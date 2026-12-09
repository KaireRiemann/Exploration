#!/usr/bin/env python3
"""Observe three-UAV LiDAR exploration and save geometry/trajectory evidence."""
import argparse
import json
import math
from pathlib import Path
import threading
import time

import numpy as np
import rospy
from nav_msgs.msg import Odometry
from sensor_msgs.msg import PointCloud2
from std_msgs.msg import Empty, Float32
from exp_comm_msgs.msg import SwarmJobC
from quadrotor_msgs.msg import PositionCommand
from swarm_exp_msgs.msg import LocalTraj


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--timeout', type=float, default=360)
    parser.add_argument('--output', default='/root/ws/Exploration/results/Diff_Exploration/marsim/verification.json')
    args = parser.parse_args()
    rospy.init_node('diff_exploration_marsim_verify', anonymous=True)
    root = Path(__file__).resolve().parent.parent
    geometry = json.loads((root/'src/Diff_Exploration/bringup/maps/maze4_geometry.json').read_text())
    transforms = np.array([b['transform'] for b in geometry['boxes']])
    centers, rotations = transforms[:,:3,3], transforms[:,:3,:3]
    half_sizes = np.array([b['size'] for b in geometry['boxes']])/2
    lock = threading.RLock()
    start = time.monotonic()
    robots = {i: dict(odom_messages=0, cloud_messages=0, empty_clouds=0, wrong_cloud_frames=0,
                      trajectories=0, commands=0, points_min=None, points_max=0,
                      path_m=0., max_speed_mps=0., max_command_step_m=0.,
                      position=None, finish_received=False, min_wall_center_distance_m=None,
                      samples_inside_wall=0) for i in (1, 2, 3)}
    samples = {i: [] for i in robots}
    volumes = {i: [] for i in (0, 1, 2, 3)}
    cloud_stamps = {i: [] for i in robots}
    last_commands = {}
    mission = {'start_elapsed_s': None, 'all_finish_elapsed_s': None}
    jobs = {'sent': 0, 'received': 0}
    separations = []
    subs = []

    def elapsed():
        return time.monotonic()-start

    def odom(msg, robot):
        with lock:
            state = robots[robot]
            p, v = msg.pose.pose.position, msg.twist.twist.linear
            pos = np.array([p.x, p.y, p.z])
            if state['position'] is not None:
                state['path_m'] += float(np.linalg.norm(pos-state['position']))
            state['position'] = pos.tolist()
            state['odom_messages'] += 1
            state['max_speed_mps'] = max(state['max_speed_mps'], math.sqrt(v.x*v.x+v.y*v.y+v.z*v.z))
            now = elapsed()
            if not samples[robot] or now-samples[robot][-1][0] >= .1:
                samples[robot].append([now, *pos.tolist()])
                # Exact distance from the vehicle center to oriented wall boxes.
                local = np.einsum('nji,nj->ni', rotations, pos-centers)
                delta = np.abs(local)-half_sizes
                distances = np.linalg.norm(np.maximum(delta,0),axis=1)+np.minimum(np.max(delta,axis=1),0)
                clearance = float(distances.min())
                old = state['min_wall_center_distance_m']
                state['min_wall_center_distance_m'] = clearance if old is None else min(old,clearance)
                state['samples_inside_wall'] += int(clearance < 0)

    def cloud(msg, robot):
        with lock:
            state = robots[robot]
            count = msg.width*msg.height
            state['cloud_messages'] += 1
            state['empty_clouds'] += int(count == 0)
            state['wrong_cloud_frames'] += int(msg.header.frame_id != 'world')
            state['points_min'] = count if state['points_min'] is None else min(count, state['points_min'])
            state['points_max'] = max(count, state['points_max'])
            cloud_stamps[robot].append(msg.header.stamp.to_sec())

    def trajectory(_msg, robot):
        with lock:
            robots[robot]['trajectories'] += 1

    def command(msg, robot):
        with lock:
            pos = np.array([msg.position.x, msg.position.y, msg.position.z])
            if robot in last_commands:
                robots[robot]['max_command_step_m'] = max(robots[robot]['max_command_step_m'],float(np.linalg.norm(pos-last_commands[robot])))
            last_commands[robot] = pos
            robots[robot]['commands'] += 1

    def volume(msg, robot):
        with lock:
            volumes[robot].append([elapsed(), msg.data])

    def job(msg, direction):
        with lock:
            jobs[direction] += 1
            if direction == 'received' and msg.from_uav in robots and msg.JobState & 2:
                robots[msg.from_uav]['finish_received'] = True

    def trigger(_msg):
        with lock:
            if mission['start_elapsed_s'] is None:
                mission['start_elapsed_s'] = elapsed()

    for i in robots:
        for suffix, kind, callback in [('odom',Odometry,odom),('cloud',PointCloud2,cloud),('position_command',PositionCommand,command)]:
            subs.append(rospy.Subscriber('/drone_%d/%s' % (i,suffix),kind,callback,i,queue_size=5))
        subs.append(rospy.Subscriber('/Murder/Traj%d'%i,LocalTraj,trajectory,i,queue_size=10))
    for i in volumes:
        topic = '/ground_node' if i == 0 else '/murder_%d'%i
        subs.append(rospy.Subscriber(topic+'/block_map/stat_v',Float32,volume,i,queue_size=10))
    for direction,suffix in [('sent','send'),('received','rec')]:
        subs.append(rospy.Subscriber('/Communication/job_'+suffix,SwarmJobC,job,direction,queue_size=100))
    subs.append(rospy.Subscriber('/start_trigger',Empty,trigger,queue_size=5))
    last_print = 0
    while not rospy.is_shutdown() and elapsed() < args.timeout:
        with lock:
            now = elapsed()
            if all(s['position'] is not None for s in robots.values()):
                positions = [np.array(s['position']) for s in robots.values()]
                separations.append([now,min(float(np.linalg.norm(positions[i]-positions[j])) for i,j in ((0,1),(0,2),(1,2)))])
            if all(s['finish_received'] for s in robots.values()) and mission['all_finish_elapsed_s'] is None:
                mission['all_finish_elapsed_s'] = now
            if now-last_print >= 20:
                print(json.dumps({'elapsed_s':round(now,1),'robots':robots,'ground_volume_m3':volumes[0][-1][1] if volumes[0] else None}),flush=True)
                last_print = now
            if mission['all_finish_elapsed_s'] is not None and now-mission['all_finish_elapsed_s'] > 15:
                break
        time.sleep(.2)
    with lock:
        for i,state in robots.items():
            stamps = cloud_stamps[i]
            state['cloud_rate_hz'] = (len(stamps)-1)/(stamps[-1]-stamps[0]) if len(stamps)>1 and stamps[-1]>stamps[0] else 0
            state['max_cloud_gap_s'] = max(np.diff(stamps)).item() if len(stamps)>1 else None
        passed = (all(s['finish_received'] and s['commands']>10 and s['trajectories']>0
                      and s['cloud_messages']>10 and s['empty_clouds']==0 and s['wrong_cloud_frames']==0
                      and s['path_m']>5 for s in robots.values())
                  and jobs['received']>0 and len(volumes[0])>1 and volumes[0][-1][1]>volumes[0][0][1])
        report = {'passed':passed,'elapsed_s':elapsed(),'mission':mission,'robots':robots,'jobs':jobs,
                  'min_swarm_separation_m':min((s[1] for s in separations),default=None),
                  'volume_history_m3':volumes,'trajectory_samples':samples,
                  'note':'Perfect-drone kinematic simulation, not closed-loop dynamics. Wall distance is center-to-box distance at 10 Hz; no continuous swept-volume safety claim.'}
        output = Path(args.output)
        output.parent.mkdir(parents=True,exist_ok=True)
        output.write_text(json.dumps(report,indent=2)+'\n')
    print('MARSIM verification %s: %s'%('PASSED' if passed else 'INCOMPLETE',args.output),flush=True)
    raise SystemExit(0 if passed else 1)


if __name__ == '__main__':
    main()
