#!/usr/bin/env python3
"""Trigger the original /takeoff interface after all three sensors and odometry streams exist."""
import time
import rospy
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Image
from std_msgs.msg import Empty


def main():
    rospy.init_node('diff_exploration_start')
    streams = {}
    subscriptions = []
    def seen(_message, name):
        streams[name] = time.monotonic()
    for robot in (1, 2, 3):
        for suffix, message_type in (
            ('ground_truth/odometry', Odometry),
            ('vi_sensor/ground_truth/odometry', Odometry),
            ('vi_sensor/camera_depth/depth/disparity', Image),
        ):
            topic = '/firefly{}/{}'.format(robot, suffix)
            subscriptions.append(rospy.Subscriber(topic, message_type, seen, callback_args=topic, queue_size=1))
    publisher = rospy.Publisher('/takeoff', Empty, queue_size=1)
    deadline = time.monotonic() + 180
    while not rospy.is_shutdown() and time.monotonic() < deadline:
        now = time.monotonic()
        if len(streams) == 9 and all(now-stamp < 3 for stamp in streams.values()) and publisher.get_num_connections() >= 3:
            rospy.loginfo('Diff_Exploration: all three UAVs ready; triggering original takeoff sequence.')
            publisher.publish(Empty())
            rospy.rostime.wallsleep(1)
            return
        rospy.loginfo_throttle(10, 'Diff_Exploration waiting for odometry/depth: %d/9 streams', len(streams))
        rospy.rostime.wallsleep(.2)
    if not rospy.is_shutdown():
        rospy.logerr('Diff_Exploration startup timed out; no takeoff was requested.')
        raise SystemExit(1)


if __name__ == '__main__':
    main()
