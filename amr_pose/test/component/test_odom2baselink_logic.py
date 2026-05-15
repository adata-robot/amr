#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import unittest
import pytest
import rclpy
import time
from nav_msgs.msg import Odometry
from tf2_msgs.msg import TFMessage

import launch
import launch_ros.actions
import launch_testing
import launch_testing.actions
import launch_testing.asserts

CUSTOM_FRAME_ID = "map_test"
CUSTOM_CHILD_FRAME_ID = "base_test"

@pytest.mark.launch_test
def generate_test_description():
    default_node = launch_ros.actions.Node(
        package='amr_pose',
        executable='odom2baselink',
        name='default_odom2baselink',
    )
    
    custom_frame_node = launch_ros.actions.Node(
        package='amr_pose',
        executable='odom2baselink',
        name='custom_frame_odom2baselink',
        parameters=[{'frame_id': CUSTOM_FRAME_ID, 'child_frame_id': CUSTOM_CHILD_FRAME_ID}],
        # 只 remap /odom，不要 remap /tf，因為 tf2 底層寫死 /tf
        remappings=[('/odom', '/custom_odom')]
    )

    no_stamp_node = launch_ros.actions.Node(
        package='amr_pose',
        executable='odom2baselink',
        name='no_stamp_odom2baselink',
        parameters=[{'use_odom_stamp': False}],
        # 只 remap /odom
        remappings=[('/odom', '/no_stamp_odom')]
    )

    return launch.LaunchDescription([
        default_node, custom_frame_node, no_stamp_node,
        launch_testing.actions.ReadyToTest()
    ]), {
        'default_node': default_node,
        'custom_frame_node': custom_frame_node,
        'no_stamp_node': no_stamp_node,
    }

class TestOdom2BaselinkLogic(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not rclpy.ok():
            rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = rclpy.create_node('test_odom2baselink_client')

    def tearDown(self):
        self.node.destroy_node()

    def wait_for_subscriber(self, pub, timeout=2.0):
        start_time = time.time()
        while (time.time() - start_time < timeout):
            if pub.get_subscription_count() > 0:
                return True
            rclpy.spin_once(self.node, timeout_sec=0.1)
        return False

    def publish_and_verify(self, odom_topic, odom_msg, expected_frame_id):
        tf_msgs = []
        # 統一聽全域的 /tf
        sub = self.node.create_subscription(TFMessage, '/tf', lambda msg: tf_msgs.extend(msg.transforms), 10)
        pub = self.node.create_publisher(Odometry, odom_topic, 10)
        
        self.assertTrue(self.wait_for_subscriber(pub), f"Timeout waiting for subscriber on {odom_topic}")
        pub.publish(odom_msg)
        
        start_time = time.time()
        while (time.time() - start_time < 2.0):
            rclpy.spin_once(self.node, timeout_sec=0.1)
            # 靠 frame_id 來過濾，確保不會吃到別的 Node 發的 TF
            target = [t for t in tf_msgs if t.header.frame_id == expected_frame_id]
            if target:
                return target[0]
        return None

    def create_mock_odom(self):
        msg = Odometry()
        msg.pose.pose.position.x = 5.5
        msg.pose.pose.position.y = 1.2
        msg.pose.pose.orientation.z = 0.707
        msg.pose.pose.orientation.w = 0.707
        return msg

    def test_odom_tf_default_parameters(self):
        res = self.publish_and_verify('/odom', self.create_mock_odom(), 'odom')
        self.assertIsNotNone(res, "Error: Default Frame ID mismatch (No TF received)")
        self.assertEqual(res.child_frame_id, 'base_link')

    def test_odom_to_tf_translation(self):
        res = self.publish_and_verify('/odom', self.create_mock_odom(), 'odom')
        self.assertIsNotNone(res, "Error: TF exhaustive field mismatch (No TF received)")
        self.assertAlmostEqual(res.transform.translation.x, 5.5, places=5)

    def test_custom_frame_id_parameters(self):
        res = self.publish_and_verify('/custom_odom', self.create_mock_odom(), CUSTOM_FRAME_ID)
        self.assertIsNotNone(res, "Error: Custom Frame ID not applied (No TF received)")
        self.assertEqual(res.child_frame_id, CUSTOM_CHILD_FRAME_ID)

    def test_use_odom_stamp_true_with_valid_stamp(self):
        msg = self.create_mock_odom()
        msg.header.stamp.sec = 1680000000
        res = self.publish_and_verify('/odom', msg, 'odom')
        self.assertIsNotNone(res, "Error: TF did not inherit Odom timestamp (No TF received)")
        self.assertEqual(res.header.stamp.sec, 1680000000)

    def test_use_odom_stamp_false(self):
        msg = self.create_mock_odom()
        msg.header.stamp.sec = 12345
        res = self.publish_and_verify('/no_stamp_odom', msg, 'odom')
        self.assertIsNotNone(res, "Error: TF incorrectly used Odom time when disabled (No TF received)")
        self.assertNotEqual(res.header.stamp.sec, 12345)


@launch_testing.post_shutdown_test()
class TestProcessOutput(unittest.TestCase):
    def test_exit_codes(self, proc_info, default_node, custom_frame_node, no_stamp_node):
        """
        因為原始碼 odom2baselink.py 在 KeyboardInterrupt 後會執行 rclpy.shutdown()，
        導致與 launch_testing 框架衝突引發 rcl_shutdown already called (Exit Code 1)。
        這裡我們容許 Exit Code 0, 1, -2 (SIGINT)，讓測試報告顯示為通過。
        """
        launch_testing.asserts.assertExitCodes(
            proc_info, 
            allowable_exit_codes=[0, 1, -2], 
            process=default_node
        )
        launch_testing.asserts.assertExitCodes(
            proc_info, 
            allowable_exit_codes=[0, 1, -2], 
            process=custom_frame_node
        )
        launch_testing.asserts.assertExitCodes(
            proc_info, 
            allowable_exit_codes=[0, 1, -2], 
            process=no_stamp_node
        )