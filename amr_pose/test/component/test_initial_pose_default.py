#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import unittest
import pytest
import rclpy
import time
from geometry_msgs.msg import PoseWithCovarianceStamped

import launch
import launch_ros.actions
import launch_testing
import launch_testing.actions

@pytest.mark.launch_test
def generate_test_description():
    dut_node = launch_ros.actions.Node(
        package='amr_pose',
        executable='initial_pose_publisher',
        name='default_initial_pose_publisher',
        output='screen'
    )

    return launch.LaunchDescription([
        dut_node,
        launch_testing.actions.ReadyToTest()
    ])


class TestInitialPoseDefault(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not rclpy.ok():
            rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = rclpy.create_node('test_initial_pose_default_client')

    def tearDown(self):
        self.node.destroy_node()

    def test_default_pose_publishing(self):
        msgs_received = []
        sub = self.node.create_subscription(
            PoseWithCovarianceStamped,
            '/initialpose',
            lambda msg: msgs_received.append(msg),
            10
        )

        # 等待發布，考慮到 2s Timer
        start_time = time.time()
        while (time.time() - start_time < 5.0) and not msgs_received:
            rclpy.spin_once(self.node, timeout_sec=0.1)

        self.assertTrue(len(msgs_received) > 0, "Error: Default pose mismatch (No message received)")
        msg = msgs_received[0]
        
        self.assertAlmostEqual(msg.pose.pose.position.x, 0.0, places=5)
        self.assertAlmostEqual(msg.pose.pose.position.y, 0.0, places=5)
        self.assertAlmostEqual(msg.pose.pose.orientation.z, 0.0, places=5)
        self.assertAlmostEqual(msg.pose.pose.orientation.w, 1.0, places=5)
