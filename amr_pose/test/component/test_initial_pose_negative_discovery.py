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
    # 測項: 1.1.2.1 節點未就緒之攔截驗證 (Negative Discovery)
    dut_node = launch_ros.actions.Node(
        package='amr_pose',
        executable='initial_pose_publisher',
        name='negative_discovery_publisher',
        output='screen'
    )

    return launch.LaunchDescription([
        dut_node,
        launch_testing.actions.ReadyToTest()
    ]), {'dut_node': dut_node}

class TestInitialPoseNegativeDiscovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not rclpy.ok(): rclpy.init()
    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()
    def setUp(self):
        self.node = rclpy.create_node('test_negative_discovery_client')
    def tearDown(self):
        self.node.destroy_node()
    def test_no_publish_before_amcl(self):
        # 測項說明：驗證在 /amcl 節點出現前，不應發布任何訊息。
        msgs_received = []
        sub = self.node.create_subscription(
            PoseWithCovarianceStamped, 
            '/initialpose', 
            lambda msg: msgs_received.append(msg), 
            10
        )
        
        start_time = time.time()
        timeout = 5.0
        while (time.time() - start_time < timeout):
            rclpy.spin_once(self.node, timeout_sec=0.1)
        
        actual_count = len(msgs_received)
        self.assertEqual(
            actual_count, 0, 
            f"Error: Node dangerously published {actual_count} message(s) before /amcl node was ready."
        )
