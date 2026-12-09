#!/usr/bin/env python3
"""Start exploration only after all three LiDAR maps have become usable."""
import time
import math
import rospy
from nav_msgs.msg import Odometry
from sensor_msgs.msg import PointCloud2
from std_msgs.msg import Empty, Float32
from quadrotor_msgs.msg import PositionCommand


def main():
    rospy.init_node('diff_exploration_marsim_start')
    seen, mapped, subscriptions, initial_positions = {}, set(), [], {}

    def sensor(msg, key):
        if isinstance(msg, PointCloud2) and msg.width*msg.height == 0:
            return
        seen[key] = time.monotonic()
        if isinstance(msg, Odometry) and key not in initial_positions:
            initial_positions[key] = msg.pose.pose.position

    def volume(msg, robot):
        if msg.data > 1:
            mapped.add(robot)

    for robot in (1, 2, 3):
        for suffix, kind in [('odom', Odometry), ('cloud', PointCloud2)]:
            topic = '/drone_%d/%s' % (robot, suffix)
            subscriptions.append(rospy.Subscriber(topic, kind, sensor, topic, queue_size=1))
        subscriptions.append(rospy.Subscriber('/murder_%d/block_map/stat_v' % robot, Float32, volume, robot, queue_size=1))
    pub = rospy.Publisher('/diff_exploration/start', Empty, queue_size=1)
    command_pubs = {i: rospy.Publisher('/drone_%d/position_command'%i, PositionCommand, queue_size=1) for i in (1,2,3)}
    deadline = time.monotonic()+180
    while not rospy.is_shutdown() and time.monotonic() < deadline:
        now = time.monotonic()
        if (len(seen) == 6 and len(mapped) == 3 and all(now-t < 2 for t in seen.values())
                and pub.get_num_connections() == 3):
            # A stationary Mid360 cannot observe the entire 0.7 m topology cell
            # around itself.  Acquire it by moving the sensor, never by injecting
            # ground-truth/free voxels into the exploration map.  This maneuver
            # assumes the configured spawn column is free (checked for maze4).
            duration = rospy.get_param('~scan_duration', 6.0)
            amplitude = rospy.get_param('~scan_amplitude', .4)
            rospy.loginfo('Diff_Exploration: initializing Mid360 map with a %.2f m vertical scan.', amplitude)
            begin = time.monotonic()
            while not rospy.is_shutdown():
                t = min(time.monotonic()-begin, duration)
                omega = 2*math.pi/duration
                s, c = math.sin(omega*t), math.cos(omega*t)
                for robot, command_pub in command_pubs.items():
                    initial = initial_positions['/drone_%d/odom'%robot]
                    cmd = PositionCommand()
                    cmd.header.stamp = rospy.Time.now()
                    cmd.header.frame_id = 'world'
                    cmd.position.x, cmd.position.y = initial.x, initial.y
                    cmd.position.z = initial.z+amplitude*s**3
                    cmd.velocity.z = 3*amplitude*omega*s*s*c
                    cmd.acceleration.z = 3*amplitude*omega*omega*(2*s*c*c-s**3)
                    cmd.trajectory_flag = PositionCommand.TRAJECTORY_STATUS_READY
                    command_pub.publish(cmd)
                if t >= duration:
                    break
                rospy.rostime.wallsleep(.02)
            if rospy.is_shutdown():
                return
            rospy.rostime.wallsleep(1)
            for command_pub in command_pubs.values():
                command_pub.unregister()
            rospy.loginfo('Diff_Exploration: LiDAR initialization complete; starting exploration.')
            pub.publish(Empty())
            rospy.rostime.wallsleep(1)
            return
        rospy.loginfo_throttle(10, 'MARSIM readiness: %d/6 streams, %d/3 initialized maps', len(seen), len(mapped))
        rospy.rostime.wallsleep(.2)
    if not rospy.is_shutdown():
        rospy.logerr('MARSIM did not become ready; exploration was not started.')
        raise SystemExit(1)


if __name__ == '__main__':
    main()
