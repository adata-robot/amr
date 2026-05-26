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
    # 測項: 1.1.1.1 預設參數發布驗證
    dut_node = launch_ros.actions.Node(
        package='amr_pose',
        executable='initial_pose_publisher',
        name='default_initial_pose_publisher',
        output='screen'
    )

    # 使用本套件內的 odom2baselink 模擬 amcl
    amcl_mock = launch_ros.actions.Node(
        package='amr_pose',
        executable='odom2baselink',
        name='amcl',
        output='screen'
    )

    return launch.LaunchDescription([
        dut_node,
        amcl_mock,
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
        # 測項說明：驗證節點在不給予任何參數時，是否正確發布 Handbook 定義的預設初始位姿。
        msgs_received = []
        sub = self.node.create_subscription(
            PoseWithCovarianceStamped,
            '/initialpose',
            lambda msg: msgs_received.append(msg),
            10
        )

        start_time = time.time()
        timeout = 10.0
        while (time.time() - start_time < timeout) and not msgs_received:
            rclpy.spin_once(self.node, timeout_sec=0.1)

        self.assertTrue(
            len(msgs_received) > 0, 
            "Error: Default initial pose not received within timeout."
        )
        msg = msgs_received[0]

        # 1. 驗證 Header (全成員遍歷)
        self.assertEqual(
            msg.header.frame_id, 'map',
            f"Error: Header frame_id mismatch. Expected: 'map', Actual: {msg.header.frame_id}"
        )
        self.assertGreater(
            msg.header.stamp.sec, 0,
            f"Error: Header timestamp is invalid. Actual sec: {msg.header.stamp.sec}"
        )

        # 2. 驗證 Position (全成員遍歷)
        self.assertAlmostEqual(
            msg.pose.pose.position.x, 0.0, places=5,
            msg=f"Error: Default position X mismatch. Expected: 0.0, Actual: {msg.pose.pose.position.x}"
        )
        self.assertAlmostEqual(
            msg.pose.pose.position.y, 0.0, places=5,
            msg=f"Error: Default position Y mismatch. Expected: 0.0, Actual: {msg.pose.pose.position.y}"
        )
        self.assertEqual(
            msg.pose.pose.position.z, 0.0,
            msg=f"Error: Default position Z mismatch. Expected: 0.0, Actual: {msg.pose.pose.position.z}"
        )

        # 3. 驗證 Orientation (全成員遍歷)
        self.assertEqual(
            msg.pose.pose.orientation.x, 0.0,
            msg=f"Error: Default orientation X mismatch. Expected: 0.0, Actual: {msg.pose.pose.orientation.x}"
        )
        self.assertEqual(
            msg.pose.pose.orientation.y, 0.0,
            msg=f"Error: Default orientation Y mismatch. Expected: 0.0, Actual: {msg.pose.pose.orientation.y}"
        )
        self.assertAlmostEqual(
            msg.pose.pose.orientation.z, 0.0, places=5,
            msg=f"Error: Default orientation Z mismatch. Expected: 0.0, Actual: {msg.pose.pose.orientation.z}"
        )
        self.assertAlmostEqual(
            msg.pose.pose.orientation.w, 1.0, places=5,
            msg=f"Error: Default orientation W mismatch. Expected: 1.0, Actual: {msg.pose.pose.orientation.w}"
        )

        # 4. 驗證協方差 (全成員遍歷關鍵項)
        self.assertAlmostEqual(
            msg.pose.covariance[0], 0.25, places=5,
            msg=f"Error: Covariance P[0] mismatch. Expected: 0.25, Actual: {msg.pose.covariance[0]}"
        )
        self.assertAlmostEqual(
            msg.pose.covariance[7], 0.25, places=5,
            msg=f"Error: Covariance P[7] mismatch. Expected: 0.25, Actual: {msg.pose.covariance[7]}"
        )
        self.assertAlmostEqual(
            msg.pose.covariance[35], 0.0685, places=5,
            msg=f"Error: Covariance P[35] mismatch. Expected: 0.0685, Actual: {msg.pose.covariance[35]}"
        )
