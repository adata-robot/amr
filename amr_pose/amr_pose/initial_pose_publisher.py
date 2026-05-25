#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseWithCovarianceStamped
from math import sin, cos


def quaternion_from_yaw(yaw):
    return 0.0, 0.0, sin(yaw / 2.0), cos(yaw / 2.0)


class InitialPosePublisher(Node):
    def __init__(self):
        super().__init__('initial_pose_publisher')

        self.declare_parameter('x', 0.0)
        self.declare_parameter('y', 0.0)
        self.declare_parameter('yaw', 0.0)

        self.x = float(self.get_parameter('x').value)
        self.y = float(self.get_parameter('y').value)
        self.yaw = float(self.get_parameter('yaw').value)

        self.pub = self.create_publisher(
            PoseWithCovarianceStamped,
            '/initialpose',
            10
        )

        self.publish_count = 0
        self.max_publish_count = 3

        self.timer = self.create_timer(1.0, self.timer_callback)

    def timer_callback(self):
        # 等 AMCL 出現
        node_names = self.get_node_names()
        if 'amcl' not in node_names:
            self.get_logger().info('Waiting for /amcl node...')
            return

        if self.publish_count >= self.max_publish_count:
            self.get_logger().info('Initial pose publish finished.')
            self.timer.cancel()
            return

        self.publish_initial_pose()
        self.publish_count += 1

    def publish_initial_pose(self):
        msg = PoseWithCovarianceStamped()
        msg.header.frame_id = 'map'
        msg.header.stamp = self.get_clock().now().to_msg()

        msg.pose.pose.position.x = self.x
        msg.pose.pose.position.y = self.y
        msg.pose.pose.position.z = 0.0

        qx, qy, qz, qw = quaternion_from_yaw(self.yaw)
        msg.pose.pose.orientation.x = qx
        msg.pose.pose.orientation.y = qy
        msg.pose.pose.orientation.z = qz
        msg.pose.pose.orientation.w = qw

        msg.pose.covariance[0] = 0.25
        msg.pose.covariance[7] = 0.25
        msg.pose.covariance[35] = 0.0685

        self.pub.publish(msg)

        self.get_logger().info(
            f'Publishing initial pose [{self.publish_count + 1}/{self.max_publish_count}]: '
            f'x={self.x}, y={self.y}, yaw={self.yaw}'
        )


def main(args=None):
    rclpy.init(args=args)
    node = InitialPosePublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()