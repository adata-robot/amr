#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import unittest
import pytest
import rclpy
import time
import math
from nav_msgs.msg import Odometry
from tf2_msgs.msg import TFMessage

import launch
import launch_ros.actions
import launch_testing
import launch_testing.actions
import launch_testing.asserts

@pytest.mark.launch_test
def generate_test_description():
    """
    SOP 1.3: 異常漏洞測試 (Robustness Tests)
    專門測試 odom_tf_publisher 在面對非法資料時的防禦能力。
    """
    robustness_node = launch_ros.actions.Node(
        package='amr_pose',
        executable='odom2baselink',
        name='robustness_odom2baselink',
        remappings=[('/odom', '/robust_odom')] # 隔離輸入
    )

    return launch.LaunchDescription([
        robustness_node,
        launch_testing.actions.ReadyToTest()
    ]), {
        'robustness_node': robustness_node,
    }

class TestOdom2BaselinkRobustness(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not rclpy.ok():
            rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = rclpy.create_node('test_odom2baselink_robustness_client')

    def tearDown(self):
        self.node.destroy_node()

    def wait_for_subscriber(self, pub, timeout=2.0):
        start_time = time.time()
        while (time.time() - start_time < timeout):
            if pub.get_subscription_count() > 0:
                return True
            rclpy.spin_once(self.node, timeout_sec=0.1)
        return False

    def send_and_check_interception(self, bad_odom, error_msg):
        """輔助函式：發送非法資料並驗證是否有 TF 產出"""
        tf_msgs_received = []
        sub = self.node.create_subscription(
            TFMessage, 
            '/tf', 
            lambda msg: tf_msgs_received.extend(msg.transforms), 
            10
        )
        pub = self.node.create_publisher(Odometry, '/robust_odom', 50)
        
        self.assertTrue(self.wait_for_subscriber(pub), "Timeout waiting for subscriber on /robust_odom")
        pub.publish(bad_odom)
        
        # 監聽 2.0 秒，看有沒有 TF 跑出來
        start_time = time.time()
        while (time.time() - start_time < 2.0):
            rclpy.spin_once(self.node, timeout_sec=0.1)
            
        # 尋找由我們節點發出的 TF (frame_id = odom)
        target = [t for t in tf_msgs_received if t.header.frame_id == 'odom']
        
        # 斷言：應該要是 0，代表成功攔截
        self.assertEqual(
            len(target), 0, 
            f"{error_msg} Found {len(target)} TF transform(s) leaked."
        )

    def test_invalid_quaternion_protection(self):
        """測項: 1.3.1.1 非法四元數防禦驗證 (All Zero Quaternion)"""
        bad_odom = Odometry()
        bad_odom.pose.pose.orientation.w = 0.0 # 非法全零
        self.send_and_check_interception(
            bad_odom, 
            "Error: Node dangerously broadcasted an invalid all-zero quaternion."
        )

    def test_nan_position_protection(self):
        """測項: 1.3.1.2 無效座標值注入驗證 (NaN Position)"""
        bad_odom = Odometry()
        bad_odom.pose.pose.position.x = float('nan') 
        bad_odom.pose.pose.orientation.w = 1.0 
        self.send_and_check_interception(
            bad_odom, 
            "Error: Node failed to intercept NaN position, risking TF Tree collapse."
        )

    def test_inf_position_protection(self):
        """測項: 1.3.1.3 無效座標值注入驗證 (INF Position)"""
        bad_odom = Odometry()
        bad_odom.pose.pose.position.y = float('inf') 
        bad_odom.pose.pose.orientation.w = 1.0 
        self.send_and_check_interception(
            bad_odom, 
            "Error: Node failed to intercept INF position, risking TF Tree collapse."
        )

    def test_covariance_explosion_protection(self):
        """測項: 1.3.1.4 協方差爆炸攔截驗證 (Covariance Explosion)"""
        bad_odom = Odometry()
        bad_odom.pose.covariance[0] = 1000.0 # 極大值
        bad_odom.pose.pose.orientation.w = 1.0
        self.send_and_check_interception(
            bad_odom, 
            "Error: Node broadcasted highly uncertain data as a rigid transform."
        )

    def test_empty_frame_id_protection(self):
        """測項: 1.3.1.5 空 Frame ID 攔截驗證 (Both Parent and Child Empty)"""
        bad_odom = Odometry()
        bad_odom.header.frame_id = ""
        bad_odom.child_frame_id = ""
        bad_odom.pose.pose.orientation.w = 1.0
        self.send_and_check_interception(
            bad_odom, 
            "Error: Node accepted empty frame_ids and broadcasted a TF anyway."
        )

    def test_empty_parent_frame_id_protection(self):
        """測項: 1.3.1.6 空父 Frame ID 攔截驗證 (Empty Parent Frame ID)"""
        bad_odom = Odometry()
        bad_odom.header.frame_id = ""
        bad_odom.child_frame_id = "base_link"
        bad_odom.pose.pose.orientation.w = 1.0
        self.send_and_check_interception(
            bad_odom, 
            "Error: Node accepted an empty parent frame_id."
        )

    def test_empty_child_frame_id_protection(self):
        """測項: 1.3.1.7 空子 Frame ID 攔截驗證 (Empty Child Frame ID)"""
        bad_odom = Odometry()
        bad_odom.header.frame_id = "odom"
        bad_odom.child_frame_id = ""
        bad_odom.pose.pose.orientation.w = 1.0
        self.send_and_check_interception(
            bad_odom, 
            "Error: Node accepted an empty child frame_id."
        )

@launch_testing.post_shutdown_test()
class TestProcessOutput(unittest.TestCase):
    def test_exit_codes(self, proc_info, robustness_node):
        launch_testing.asserts.assertExitCodes(
            proc_info, allowable_exit_codes=[0], process=robustness_node
        )
