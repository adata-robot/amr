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
        name='singleshot_initial_pose_publisher',
        output='screen'
    )

    return launch.LaunchDescription([
        dut_node,
        launch_testing.actions.ReadyToTest()
    ])


class TestInitialPoseSingleShot(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not rclpy.ok():
            rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = rclpy.create_node('test_initial_pose_singleshot_client')

    def tearDown(self):
        self.node.destroy_node()

    def test_single_shot_publishing_mechanism(self):
        msgs_received = []
        sub = self.node.create_subscription(
            PoseWithCovarianceStamped,
            '/initialpose',
            lambda msg: msgs_received.append(msg),
            10
        )

        # 等待第一筆
        start_time = time.time()
        while (time.time() - start_time < 5.0) and not msgs_received:
            rclpy.spin_once(self.node, timeout_sec=0.1)
            
        self.assertEqual(len(msgs_received), 1, "Error: Initial message not received.")

        # 再等 4 秒確保無後續
        start_time_extra = time.time()
        while (time.time() - start_time_extra < 4.0):
            rclpy.spin_once(self.node, timeout_sec=0.1)

        self.assertEqual(len(msgs_received), 1, f"Error: Multiple messages detected. Received {len(msgs_received)}.")
