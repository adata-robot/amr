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

TEST_PARAM_X = 1.5
TEST_PARAM_Y = 2.0
TEST_PARAM_YAW = 3.1415926535

@pytest.mark.launch_test
def generate_test_description():
    # 測項: 1.1.1.2 邊界 Yaw 角轉換驗證 (Pi)
    dut_node = launch_ros.actions.Node(
        package='amr_pose',
        executable='initial_pose_publisher',
        name='custom_initial_pose_publisher',
        parameters=[{'x': TEST_PARAM_X, 'y': TEST_PARAM_Y, 'yaw': TEST_PARAM_YAW}],
        output='screen'
    )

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


class TestInitialPoseCustomYaw(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not rclpy.ok():
            rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = rclpy.create_node('test_initial_pose_custom_client')

    def tearDown(self):
        self.node.destroy_node()

    def test_yaw_to_quaternion_conversion(self):
        # 測項說明：驗證當 Yaw 角為 Pi 時，內部的自定義四元數轉換邏輯是否精確。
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
            "Error: Custom initial pose not received within timeout."
        )
        msg = msgs_received[0]

        # 1. 驗證位姿 (全成員遍歷)
        self.assertAlmostEqual(
            msg.pose.pose.position.x, TEST_PARAM_X, places=5,
            msg=f"Error: Position X mismatch. Expected: {TEST_PARAM_X}, Actual: {msg.pose.pose.position.x}"
        )
        self.assertAlmostEqual(
            msg.pose.pose.position.y, TEST_PARAM_Y, places=5,
            msg=f"Error: Position Y mismatch. Expected: {TEST_PARAM_Y}, Actual: {msg.pose.pose.position.y}"
        )
        self.assertEqual(
            msg.pose.pose.position.z, 0.0,
            msg=f"Error: Position Z mismatch. Expected: 0.0, Actual: {msg.pose.pose.position.z}"
        )

        # 2. 驗證旋轉 (全成員遍歷)
        # 對於 Yaw=Pi, 四元數應為 (0, 0, 1, 0)
        self.assertEqual(
            msg.pose.pose.orientation.x, 0.0,
            msg=f"Error: Orientation X mismatch at Pi. Expected: 0.0, Actual: {msg.pose.pose.orientation.x}"
        )
        self.assertEqual(
            msg.pose.pose.orientation.y, 0.0,
            msg=f"Error: Orientation Y mismatch at Pi. Expected: 0.0, Actual: {msg.pose.pose.orientation.y}"
        )
        self.assertAlmostEqual(
            msg.pose.pose.orientation.z, 1.0, places=5,
            msg=f"Error: Orientation Z mismatch at Pi. Expected: 1.0, Actual: {msg.pose.pose.orientation.z}"
        )
        self.assertAlmostEqual(
            msg.pose.pose.orientation.w, 0.0, places=5,
            msg=f"Error: Orientation W mismatch at Pi. Expected: 0.0, Actual: {msg.pose.pose.orientation.w}"
        )

        # 3. 驗證協方差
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
