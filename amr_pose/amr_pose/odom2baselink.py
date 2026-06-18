#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rclpy
from rclpy.node import Node

from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped

from tf2_ros import TransformBroadcaster


class OdomTFPublisher(Node):

    def __init__(self):
        super().__init__('odom_tf_publisher')

        # Parameters
        self.declare_parameter('frame_id', 'odom')
        self.declare_parameter('child_frame_id', 'base_link')
        self.declare_parameter('use_odom_stamp', True)

        self.frame_id = self.get_parameter('frame_id').value
        self.child_frame_id = self.get_parameter('child_frame_id').value
        self.use_odom_stamp = self.get_parameter('use_odom_stamp').value

        self.has_received_odom = False

        # TF broadcaster
        self.br = TransformBroadcaster(self)

        # Subscriber
        self.sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            50
        )

        # Timer to broadcast zero TF before odom is received (20Hz / 0.05s)
        self.timer = self.create_wall_timer(0.05, self.timer_callback)

        self.get_logger().info('Odom TF publisher started with initial zero TF fallback (ROS2)')

    def timer_callback(self):
        if not self.has_received_odom:
            t = TransformStamped()
            t.header.stamp = self.get_clock().now().to_msg()
            t.header.frame_id = self.frame_id
            t.child_frame_id = self.child_frame_id

            # Default zero position and orientation
            t.transform.translation.x = 0.0
            t.transform.translation.y = 0.0
            t.transform.translation.z = 0.0
            t.transform.rotation.x = 0.0
            t.transform.rotation.y = 0.0
            t.transform.rotation.z = 0.0
            t.transform.rotation.w = 1.0

            self.br.sendTransform(t)

    def odom_callback(self, msg: Odometry):
        if not self.has_received_odom:
            self.has_received_odom = True
            self.get_logger().info('Received first odom. Switching to active odom tracking.')
            if self.timer is not None:
                self.timer.destroy()
                self.timer = None

        t = TransformStamped()

        # 🔥 timestamp handling (important)
        if self.use_odom_stamp and msg.header.stamp.sec != 0:
            t.header.stamp = msg.header.stamp
        else:
            t.header.stamp = self.get_clock().now().to_msg()

        t.header.frame_id = self.frame_id
        t.child_frame_id = self.child_frame_id

        # position
        t.transform.translation.x = msg.pose.pose.position.x
        t.transform.translation.y = msg.pose.pose.position.y
        t.transform.translation.z = msg.pose.pose.position.z

        # orientation
        t.transform.rotation = msg.pose.pose.orientation

        self.br.sendTransform(t)


def main(args=None):
    rclpy.init(args=args)
    node = OdomTFPublisher()

    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()