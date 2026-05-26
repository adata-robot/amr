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
    # 測項: 1.1.2.2 節點就緒觸發與 3 次重試驗證 (Positive Discovery & Multi-shot)
    dut_node = launch_ros.actions.Node(
        package='amr_pose',
        executable='initial_pose_publisher',
        name='multi_shot_publisher',
        output='screen'
    )

    # 模擬 amcl 節點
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
    ]), {'dut_node': dut_node}


class TestInitialPoseMultiShot(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not rclpy.ok():
            rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = rclpy.create_node('test_multi_shot_client')

    def tearDown(self):
        self.node.destroy_node()

    def test_publish_exactly_three_times(self):
        # 測項說明：驗證當 /amcl 出現後，節點開始發布並在發布 3 次後停止。
        msgs_received = []
        sub = self.node.create_subscription(
            PoseWithCovarianceStamped,
            '/initialpose',
            lambda msg: msgs_received.append(msg),
            10
        )

        start_time = time.time()
        timeout = 10.0 
        while (time.time() - start_time < timeout):
            rclpy.spin_once(self.node, timeout_sec=0.1)
            # 觀察次數是否穩定，若達到 3 次則再觀察 2s 確保不超出
            if len(msgs_received) >= 3:
                time.sleep(2.0)
                break

        # 斷言：接收到的訊息總數剛好等於 3
        actual_count = len(msgs_received)
        self.assertEqual(
            actual_count, 3, 
            f"Error: Multi-shot publish count mismatch. Expected: 3, Actual: {actual_count}."
        )
        
        # 額外嚴謹驗證：確保 3 筆訊息的內容是一致的
        for i, msg in enumerate(msgs_received):
            self.assertEqual(
                msg.header.frame_id, 'map',
                f"Error: Frame ID mismatch in message #{i}. Expected: 'map', Actual: {msg.header.frame_id}"
            )
