#!/usr/bin/env python3
"""Convert the existing MINCO sampler's instantaneous setpoint to MARSIM."""
import math
import rospy
from quadrotor_msgs.msg import PositionCommand
from trajectory_msgs.msg import MultiDOFJointTrajectory


def main():
    rospy.init_node('diff_exploration_command_adapter')
    publisher = rospy.Publisher('~position_command', PositionCommand, queue_size=1)

    def command(msg):
        # This interface is an instantaneous setpoint, not a queued trajectory.
        if len(msg.points) != 1 or len(msg.points[0].transforms) != 1:
            rospy.logerr_throttle(2, 'Expected exactly one sampled MINCO setpoint')
            return
        point = msg.points[0]
        transform = point.transforms[0]
        q = transform.rotation
        out = PositionCommand()
        out.header.stamp = rospy.Time.now()
        out.header.frame_id = 'world'
        out.position.x, out.position.y, out.position.z = (
            transform.translation.x, transform.translation.y, transform.translation.z)
        if point.velocities:
            out.velocity = point.velocities[0].linear
            out.yaw_dot = point.velocities[0].angular.z
        if point.accelerations:
            out.acceleration = point.accelerations[0].linear
        out.yaw = math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))
        out.trajectory_flag = PositionCommand.TRAJECTORY_STATUS_READY
        publisher.publish(out)

    rospy.Subscriber('~trajectory', MultiDOFJointTrajectory, command, queue_size=1, tcp_nodelay=True)
    rospy.spin()


if __name__ == '__main__':
    main()
