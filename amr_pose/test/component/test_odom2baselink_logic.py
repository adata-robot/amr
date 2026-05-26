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
        remappings=[('/odom', '/custom_odom')]
    )

    no_stamp_node = launch_ros.actions.Node(
        package='amr_pose',
        executable='odom2baselink',
        name='no_stamp_odom2baselink',
        parameters=[{'use_odom_stamp': False}],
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
        sub = self.node.create_subscription(TFMessage, '/tf', lambda msg: tf_msgs.extend(msg.transforms), 10)
        pub = self.node.create_publisher(Odometry, odom_topic, 50)
        
        self.assertTrue(self.wait_for_subscriber(pub), f"Timeout waiting for subscriber on {odom_topic}")
        pub.publish(odom_msg)
        
        start_time = time.time()
        while (time.time() - start_time < 2.0):
            rclpy.spin_once(self.node, timeout_sec=0.1)
            target = [t for t in tf_msgs if t.header.frame_id == expected_frame_id]
            if target:
                return target[0]
        return None

    def create_mock_odom(self):
        msg = Odometry()
        msg.pose.pose.position.x = 5.5
        msg.pose.pose.position.y = 1.2
        msg.pose.pose.position.z = 0.0
        msg.pose.pose.orientation.x = 0.0
        msg.pose.pose.orientation.y = 0.0
        msg.pose.pose.orientation.z = 0.707
        msg.pose.pose.orientation.w = 0.707
        return msg

    def test_odom_tf_default_parameters(self):
        # 1.2.1.1 預設參數與 TF 結構驗證
        res = self.publish_and_verify('/odom', self.create_mock_odom(), 'odom')
        self.assertIsNotNone(res, "Error: No TF message received for default parameters.")
        self.assertEqual(
            res.header.frame_id, 'odom',
            f"Error: Default parent frame_id mismatch. Expected: 'odom', Actual: {res.header.frame_id}"
        )
        self.assertEqual(
            res.child_frame_id, 'base_link',
            f"Error: Default child frame_id mismatch. Expected: 'base_link', Actual: {res.child_frame_id}"
        )

    def test_odom_to_tf_translation(self):
        # 1.2.1.2 正常 Odometry 對應 TF 驗證 (全成員遍歷)
        res = self.publish_and_verify('/odom', self.create_mock_odom(), 'odom')
        self.assertIsNotNone(res, "Error: No TF message received for translation verification.")
        
        # 驗證 Translation
        self.assertAlmostEqual(
            res.transform.translation.x, 5.5, places=5,
            msg=f"Error: TF translation.x mismatch. Expected: 5.5, Actual: {res.transform.translation.x}"
        )
        self.assertAlmostEqual(
            res.transform.translation.y, 1.2, places=5,
            msg=f"Error: TF translation.y mismatch. Expected: 1.2, Actual: {res.transform.translation.y}"
        )
        self.assertEqual(
            res.transform.translation.z, 0.0,
            msg=f"Error: TF translation.z mismatch. Expected: 0.0, Actual: {res.transform.translation.z}"
        )

        # 驗證 Rotation
        self.assertEqual(
            res.transform.rotation.x, 0.0,
            msg=f"Error: TF rotation.x mismatch. Expected: 0.0, Actual: {res.transform.rotation.x}"
        )
        self.assertEqual(
            res.transform.rotation.y, 0.0,
            msg=f"Error: TF rotation.y mismatch. Expected: 0.0, Actual: {res.transform.rotation.y}"
        )
        self.assertAlmostEqual(
            res.transform.rotation.z, 0.707, places=3,
            msg=f"Error: TF rotation.z mismatch. Expected: 0.707, Actual: {res.transform.rotation.z}"
        )
        self.assertAlmostEqual(
            res.transform.rotation.w, 0.707, places=3,
            msg=f"Error: TF rotation.w mismatch. Expected: 0.707, Actual: {res.transform.rotation.w}"
        )

    def test_custom_frame_id_parameters(self):
        # 1.2.1.3 自定義 Frame ID 參數驗證
        res = self.publish_and_verify('/custom_odom', self.create_mock_odom(), CUSTOM_FRAME_ID)
        self.assertIsNotNone(res, "Error: No TF message received for custom frame parameters.")
        self.assertEqual(
            res.header.frame_id, CUSTOM_FRAME_ID,
            f"Error: Custom parent frame_id mismatch. Expected: {CUSTOM_FRAME_ID}, Actual: {res.header.frame_id}"
        )
        self.assertEqual(
            res.child_frame_id, CUSTOM_CHILD_FRAME_ID,
            f"Error: Custom child frame_id mismatch. Expected: {CUSTOM_CHILD_FRAME_ID}, Actual: {res.child_frame_id}"
        )

    def test_use_odom_stamp_true_with_valid_stamp(self):
        # 1.2.2.1 Odom 時間戳繼承驗證
        msg = self.create_mock_odom()
        expected_sec = 1680000000
        msg.header.stamp.sec = expected_sec
        res = self.publish_and_verify('/odom', msg, 'odom')
        self.assertIsNotNone(res, "Error: No TF message received for timestamp inheritance test.")
        self.assertEqual(
            res.header.stamp.sec, expected_sec,
            f"Error: TF did not inherit Odom timestamp. Expected sec: {expected_sec}, Actual: {res.header.stamp.sec}"
        )

    def test_use_odom_stamp_true_with_zero_stamp(self):
        # 1.2.2.2 Odom 時間為零之回退驗證
        msg = self.create_mock_odom()
        msg.header.stamp.sec = 0 
        res = self.publish_and_verify('/odom', msg, 'odom')
        self.assertIsNotNone(res, "Error: No TF message received for zero timestamp fallback test.")
        self.assertGreater(
            res.header.stamp.sec, 0, 
            f"Error: TF did not fallback to system time when Odom stamp was 0. Actual sec: {res.header.stamp.sec}"
        )

    def test_use_odom_stamp_false(self):
        # 1.2.2.3 強制系統時間策略驗證
        msg = self.create_mock_odom()
        invalid_sec = 99999
        msg.header.stamp.sec = invalid_sec
        res = self.publish_and_verify('/no_stamp_odom', msg, 'odom')
        self.assertIsNotNone(res, "Error: No TF message received for forced system time strategy.")
        self.assertNotEqual(
            res.header.stamp.sec, invalid_sec,
            f"Error: TF incorrectly used Odom time when strategy was set to False. Value: {invalid_sec}"
        )


@launch_testing.post_shutdown_test()
class TestProcessOutput(unittest.TestCase):
    def test_exit_codes(self, proc_info, default_node, custom_frame_node, no_stamp_node):
        launch_testing.asserts.assertExitCodes(
            proc_info, 
            allowable_exit_codes=[0], 
            process=default_node
        )
        launch_testing.asserts.assertExitCodes(
            proc_info, 
            allowable_exit_codes=[0], 
            process=custom_frame_node
        )
        launch_testing.asserts.assertExitCodes(
            proc_info, 
            allowable_exit_codes=[0], 
            process=no_stamp_node
        )
