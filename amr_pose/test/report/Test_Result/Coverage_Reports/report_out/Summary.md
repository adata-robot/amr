# Summary - ROS2 Code Coverage (arm64)

|||
|:---|:---|
| Generated on: | 06/29/2026 - 02:42:29 |
| Coverage date: | 06/29/2026 - 02:40:57 |
| Parser: | MultiReport (2x Cobertura) |
| Assemblies: | 46 |
| Classes: | 219 |
| Files: | 219 |
| **Line coverage:** | 56.7% (5523 of 9724) |
| Covered lines: | 5523 |
| Uncovered lines: | 4201 |
| Coverable lines: | 9724 |
| Total lines: | 35688 |
| **Branch coverage:** | 30.6% (6729 of 21950) |
| Covered branches: | 6729 |
| Total branches: | 21950 |
| **Method coverage:** | [Feature is only available for sponsors](https://reportgenerator.io/pro) |

# Risk Hotspots

No risk hotspots found.

# Coverage

| **Name** | **Covered** | **Uncovered** | **Coverable** | **Total** | **Line coverage** | **Covered** | **Total** | **Branch coverage** |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| **.** | **0** | **116** | **116** | **193** | **0%** | **0** | **0** | **** |
| __init__.py | 0 | 0 | 0 | 0 |  | 0 | 0 |  |
| initial_pose_publisher.py | 0 | 55 | 55 | 87 | 0% | 0 | 0 |  |
| odom2baselink.py | 0 | 61 | 61 | 106 | 0% | 0 | 0 |  |
| **src.navigation2.nav2_behavior_tree.include.nav2_behavior_tree** | **247** | **66** | **313** | **1151** | **78.9%** | **296** | **848** | **34.9%** |
| behavior_tree_engine_hpp | 0 | 1 | 1 | 101 | 0% | 0 | 0 |  |
| bt_action_node_hpp | 110 | 44 | 154 | 484 | 71.4% | 133 | 418 | 31.8% |
| bt_cancel_action_node_hpp | 34 | 8 | 42 | 179 | 80.9% | 57 | 180 | 31.6% |
| bt_conversions_hpp | 40 | 0 | 40 | 116 | 100% | 30 | 43 | 69.7% |
| bt_service_node_hpp | 63 | 13 | 76 | 271 | 82.8% | 76 | 207 | 36.7% |
| **src.navigation2.nav2_behavior_tree.include.nav2_behavior_tree.plugins.action** | **159** | **38** | **197** | **2324** | **80.7%** | **193** | **482** | **40%** |
| assisted_teleop_action_hpp | 5 | 0 | 5 | 70 | 100% | 6 | 12 | 50% |
| assisted_teleop_cancel_node_hpp | 3 | 0 | 3 | 59 | 100% | 1 | 2 | 50% |
| back_up_action_hpp | 6 | 0 | 6 | 65 | 100% | 8 | 16 | 50% |
| back_up_cancel_node_hpp | 3 | 0 | 3 | 59 | 100% | 1 | 2 | 50% |
| clear_costmap_service_hpp | 8 | 0 | 8 | 127 | 100% | 8 | 16 | 50% |
| compute_and_track_route_action_hpp | 0 | 18 | 18 | 131 | 0% | 0 | 56 | 0% |
| compute_path_through_poses_action_hpp | 7 | 0 | 7 | 90 | 100% | 11 | 22 | 50% |
| compute_path_to_pose_action_hpp | 7 | 0 | 7 | 90 | 100% | 11 | 22 | 50% |
| compute_route_action_hpp | 0 | 14 | 14 | 110 | 0% | 0 | 40 | 0% |
| controller_cancel_node_hpp | 3 | 0 | 3 | 59 | 100% | 1 | 2 | 50% |
| controller_selector_node_hpp | 6 | 0 | 6 | 99 | 100% | 8 | 16 | 50% |
| drive_on_heading_action_hpp | 6 | 0 | 6 | 60 | 100% | 8 | 16 | 50% |
| drive_on_heading_cancel_node_hpp | 3 | 0 | 3 | 59 | 100% | 1 | 2 | 50% |
| follow_path_action_hpp | 6 | 0 | 6 | 74 | 100% | 8 | 16 | 50% |
| get_pose_from_path_action_hpp | 7 | 0 | 7 | 55 | 100% | 7 | 14 | 50% |
| goal_checker_selector_node_hpp | 6 | 0 | 6 | 97 | 100% | 8 | 16 | 50% |
| navigate_through_poses_action_hpp | 5 | 0 | 5 | 68 | 100% | 6 | 12 | 50% |
| navigate_to_pose_action_hpp | 5 | 0 | 5 | 66 | 100% | 6 | 12 | 50% |
| planner_selector_node_hpp | 6 | 0 | 6 | 100 | 100% | 8 | 16 | 50% |
| progress_checker_selector_node_hpp | 6 | 0 | 6 | 96 | 100% | 8 | 16 | 50% |
| remove_passed_goals_action_hpp | 9 | 0 | 9 | 63 | 100% | 13 | 26 | 50% |
| smooth_path_action_hpp | 10 | 1 | 11 | 81 | 90.9% | 16 | 32 | 50% |
| smoother_selector_node_hpp | 6 | 0 | 6 | 99 | 100% | 8 | 16 | 50% |
| spin_action_hpp | 6 | 0 | 6 | 68 | 100% | 8 | 16 | 50% |
| spin_cancel_node_hpp | 3 | 0 | 3 | 59 | 100% | 1 | 2 | 50% |
| truncate_path_action_hpp | 7 | 0 | 7 | 74 | 100% | 7 | 14 | 50% |
| truncate_path_local_action_hpp | 13 | 5 | 18 | 124 | 72.2% | 20 | 40 | 50% |
| wait_action_hpp | 4 | 0 | 4 | 63 | 100% | 4 | 8 | 50% |
| wait_cancel_node_hpp | 3 | 0 | 3 | 59 | 100% | 1 | 2 | 50% |
| **src.navigation2.nav2_behavior_tree.include.nav2_behavior_tree.plugins.condition** | **29** | **21** | **50** | **902** | **58%** | **34** | **108** | **31.4%** |
| distance_traveled_condition_hpp | 0 | 6 | 6 | 82 | 0% | 0 | 18 | 0% |
| globally_updated_goal_condition_hpp | 0 | 2 | 2 | 73 | 0% | 0 | 2 | 0% |
| goal_reached_condition_hpp | 7 | 0 | 7 | 101 | 100% | 9 | 18 | 50% |
| goal_updated_condition_hpp | 0 | 2 | 2 | 67 | 0% | 0 | 2 | 0% |
| is_battery_charging_condition_hpp | 5 | 0 | 5 | 81 | 100% | 4 | 8 | 50% |
| is_battery_low_condition_hpp | 7 | 1 | 8 | 88 | 87.5% | 9 | 18 | 50% |
| is_path_valid_condition_hpp | 5 | 0 | 5 | 75 | 100% | 5 | 10 | 50% |
| is_stuck_condition_hpp | 0 | 1 | 1 | 110 | 0% | 0 | 2 | 0% |
| path_expiring_timer_condition_hpp | 0 | 5 | 5 | 73 | 0% | 0 | 10 | 0% |
| time_expired_condition_hpp | 0 | 4 | 4 | 70 | 0% | 0 | 6 | 0% |
| transform_available_condition_hpp | 5 | 0 | 5 | 82 | 100% | 7 | 14 | 50% |
| **src.navigation2.nav2_behavior_tree.include.nav2_behavior_tree.plugins.control** | **1** | **6** | **7** | **269** | **14.2%** | **0** | **10** | **0%** |
| pipeline_sequence_hpp | 0 | 1 | 1 | 93 | 0% | 0 | 2 | 0% |
| recovery_node_hpp | 1 | 4 | 5 | 82 | 20% | 0 | 6 | 0% |
| round_robin_node_hpp | 0 | 1 | 1 | 94 | 0% | 0 | 2 | 0% |
| **src.navigation2.nav2_behavior_tree.include.nav2_behavior_tree.plugins.decorator** | **22** | **23** | **45** | **600** | **48.8%** | **14** | **74** | **18.9%** |
| distance_controller_hpp | 0 | 6 | 6 | 82 | 0% | 0 | 18 | 0% |
| goal_updated_controller_hpp | 0 | 2 | 2 | 68 | 0% | 0 | 2 | 0% |
| goal_updater_node_hpp | 5 | 0 | 5 | 85 | 100% | 5 | 10 | 50% |
| path_longer_on_approach_hpp | 6 | 2 | 8 | 113 | 75% | 7 | 14 | 50% |
| rate_controller_hpp | 0 | 4 | 4 | 66 | 0% | 0 | 6 | 0% |
| single_trigger_node_hpp | 1 | 2 | 3 | 63 | 33.3% | 0 | 2 | 0% |
| speed_controller_hpp | 10 | 7 | 17 | 123 | 58.8% | 2 | 22 | 9% |
| **src.navigation2.nav2_behavior_tree.src** | **0** | **35** | **35** | **112** | **0%** | **0** | **118** | **0%** |
| behavior_tree_engine_cpp | 0 | 35 | 35 | 112 | 0% | 0 | 118 | 0% |
| **src.navigation2.nav2_behaviors.include.nav2_behaviors** | **0** | **92** | **92** | **275** | **0%** | **102** | **293** | **34.8%** |
| timed_behavior_hpp | 0 | 92 | 92 | 275 | 0% | 102 | 293 | 34.8% |
| **src.navigation2.nav2_behaviors.include.nav2_behaviors.plugins** | **0** | **112** | **112** | **311** | **0%** | **0** | **344** | **0%** |
| back_up_hpp | 0 | 1 | 1 | 35 | 0% | 0 | 2 | 0% |
| drive_on_heading_hpp | 0 | 111 | 111 | 276 | 0% | 0 | 342 | 0% |
| **src.navigation2.nav2_behaviors.src** | **0** | **99** | **99** | **222** | **0%** | **0** | **378** | **0%** |
| behavior_server_cpp | 0 | 92 | 92 | 192 | 0% | 0 | 360 | 0% |
| main_cpp | 0 | 7 | 7 | 30 | 0% | 0 | 18 | 0% |
| **src.navigation2.nav2_constrained_smoother.include.nav2_constrained_smoother** | **272** | **38** | **310** | **1081** | **87.7%** | **299** | **550** | **54.3%** |
| constrained_smoother_hpp | 2 | 0 | 2 | 104 | 100% | 3 | 8 | 37.5% |
| options_hpp | 89 | 0 | 89 | 202 | 100% | 187 | 308 | 60.7% |
| smoother_cost_function_hpp | 44 | 18 | 62 | 252 | 70.9% | 9 | 17 | 52.9% |
| smoother_hpp | 113 | 15 | 128 | 401 | 88.2% | 86 | 201 | 42.7% |
| utils_hpp | 24 | 5 | 29 | 122 | 82.7% | 14 | 16 | 87.5% |
| **src.navigation2.nav2_constrained_smoother.src** | **42** | **5** | **47** | **167** | **89.3%** | **53** | **113** | **46.9%** |
| constrained_smoother_cpp | 42 | 5 | 47 | 167 | 89.3% | 53 | 113 | 46.9% |
| **src.navigation2.nav2_controller.include.nav2_controller** | **0** | **8** | **8** | **278** | **0%** | **0** | **8** | **0%** |
| controller_server_hpp | 0 | 8 | 8 | 278 | 0% | 0 | 8 | 0% |
| **src.navigation2.nav2_controller.include.nav2_controller.plugins** | **1** | **1** | **2** | **145** | **50%** | **4** | **8** | **50%** |
| pose_progress_checker_hpp | 1 | 0 | 1 | 67 | 100% | 4 | 6 | 66.6% |
| position_goal_checker_hpp | 0 | 1 | 1 | 78 | 0% | 0 | 2 | 0% |
| **src.navigation2.nav2_controller.src** | **53** | **337** | **390** | **709** | **13.5%** | **116** | **1637** | **7%** |
| controller_server_cpp | 53 | 330 | 383 | 681 | 13.8% | 116 | 1619 | 7.1% |
| main_cpp | 0 | 7 | 7 | 28 | 0% | 0 | 18 | 0% |
| **src.navigation2.nav2_costmap_2d.include.nav2_costmap_2d** | **137** | **109** | **246** | **3927** | **55.6%** | **149** | **277** | **53.7%** |
| costmap_2d_hpp | 25 | 43 | 68 | 572 | 36.7% | 39 | 44 | 88.6% |
| costmap_2d_publisher_hpp | 16 | 0 | 16 | 181 | 100% | 4 | 8 | 50% |
| costmap_2d_ros_hpp | 4 | 7 | 11 | 419 | 36.3% | 4 | 24 | 16.6% |
| costmap_layer_hpp | 4 | 0 | 4 | 180 | 100% | 1 | 2 | 50% |
| costmap_math_hpp | 4 | 0 | 4 | 68 | 100% | 7 | 8 | 87.5% |
| costmap_subscriber_hpp | 1 | 0 | 1 | 78 | 100% | 3 | 6 | 50% |
| costmap_topic_collision_checker_hpp | 1 | 0 | 1 | 101 | 100% | 2 | 4 | 50% |
| denoise_layer_hpp | 2 | 0 | 2 | 131 | 100% | 1 | 2 | 50% |
| exceptions_hpp | 3 | 2 | 5 | 72 | 60% | 2 | 6 | 33.3% |
| footprint_collision_checker_hpp | 1 | 2 | 3 | 89 | 33.3% | 8 | 26 | 30.7% |
| footprint_subscriber_hpp | 1 | 0 | 1 | 99 | 100% | 2 | 4 | 50% |
| inflation_layer_hpp | 22 | 5 | 27 | 272 | 81.4% | 20 | 21 | 95.2% |
| layer_hpp | 9 | 3 | 12 | 194 | 75% | 11 | 22 | 50% |
| layered_costmap_hpp | 16 | 3 | 19 | 237 | 84.2% | 40 | 51 | 78.4% |
| observation_buffer_hpp | 0 | 5 | 5 | 157 | 0% | 0 | 4 | 0% |
| observation_hpp | 16 | 13 | 29 | 135 | 55.1% | 3 | 8 | 37.5% |
| obstacle_layer_hpp | 4 | 1 | 5 | 260 | 80% | 0 | 0 |  |
| range_sensor_layer_hpp | 4 | 5 | 9 | 237 | 44.4% | 1 | 6 | 16.6% |
| static_layer_hpp | 0 | 1 | 1 | 207 | 0% | 0 | 0 |  |
| voxel_layer_hpp | 4 | 19 | 23 | 238 | 17.3% | 1 | 31 | 3.2% |
| **src.navigation2.nav2_costmap_2d.include.nav2_costmap_2d.costmap_filters** | **4** | **1** | **5** | **248** | **80%** | **1** | **2** | **50%** |
| costmap_filter_hpp | 4 | 1 | 5 | 248 | 80% | 1 | 2 | 50% |
| **src.navigation2.nav2_costmap_2d.include.nav2_costmap_2d.denoise** | **287** | **22** | **309** | **1262** | **92.8%** | **279** | **431** | **64.7%** |
| image_hpp | 40 | 1 | 41 | 207 | 97.5% | 110 | 154 | 71.4% |
| image_processing_hpp | 247 | 21 | 268 | 1055 | 92.1% | 169 | 277 | 61% |
| **src.navigation2.nav2_costmap_2d.src** | **1005** | **781** | **1786** | **3919** | **56.2%** | **1001** | **3301** | **30.3%** |
| array_parser_cpp | 40 | 1 | 41 | 105 | 97.5% | 38 | 44 | 86.3% |
| clear_costmap_service_cpp | 27 | 47 | 74 | 167 | 36.4% | 28 | 108 | 25.9% |
| costmap_2d_cloud_cpp | 0 | 101 | 101 | 231 | 0% | 0 | 154 | 0% |
| costmap_2d_cpp | 141 | 112 | 253 | 556 | 55.7% | 49 | 109 | 44.9% |
| costmap_2d_markers_cpp | 0 | 69 | 69 | 162 | 0% | 0 | 128 | 0% |
| costmap_2d_node_cpp | 0 | 7 | 7 | 51 | 0% | 0 | 18 | 0% |
| costmap_2d_publisher_cpp | 46 | 94 | 140 | 264 | 32.8% | 46 | 204 | 22.5% |
| costmap_2d_ros_cpp | 321 | 109 | 430 | 769 | 74.6% | 511 | 1459 | 35% |
| costmap_layer_cpp | 36 | 57 | 93 | 218 | 38.7% | 26 | 82 | 31.7% |
| costmap_math_cpp | 14 | 0 | 14 | 59 | 100% | 4 | 4 | 100% |
| costmap_subscriber_cpp | 35 | 14 | 49 | 97 | 71.4% | 42 | 95 | 44.2% |
| costmap_topic_collision_checker_cpp | 31 | 11 | 42 | 103 | 73.8% | 31 | 126 | 24.6% |
| footprint_collision_checker_cpp | 44 | 3 | 47 | 149 | 93.6% | 25 | 26 | 96.1% |
| footprint_cpp | 96 | 5 | 101 | 220 | 95% | 79 | 173 | 45.6% |
| footprint_subscriber_cpp | 34 | 15 | 49 | 117 | 69.3% | 26 | 64 | 40.6% |
| layer_cpp | 43 | 3 | 46 | 119 | 93.4% | 29 | 58 | 50% |
| layered_costmap_cpp | 97 | 37 | 134 | 296 | 72.3% | 67 | 293 | 22.8% |
| observation_buffer_cpp | 0 | 96 | 96 | 236 | 0% | 0 | 156 | 0% |
| **src.navigation2.nav2_dwb_controller_plugin.costmap_queue.include.costmap_queue** | **47** | **1** | **48** | **419** | **97.9%** | **35** | **43** | **81.3%** |
| costmap_queue_hpp | 9 | 0 | 9 | 189 | 100% | 4 | 4 | 100% |
| limited_costmap_queue_hpp | 1 | 0 | 1 | 58 | 100% | 0 | 0 |  |
| map_based_queue_hpp | 37 | 1 | 38 | 172 | 97.3% | 31 | 39 | 79.4% |
| **src.navigation2.nav2_dwb_controller_plugin.costmap_queue.src** | **62** | **1** | **63** | **191** | **98.4%** | **27** | **29** | **93.1%** |
| costmap_queue_cpp | 54 | 1 | 55 | 137 | 98.1% | 26 | 28 | 92.8% |
| limited_costmap_queue_cpp | 8 | 0 | 8 | 54 | 100% | 1 | 1 | 100% |
| **src.navigation2.nav2_dwb_controller_plugin.dwb_core.include.dwb_core** | **0** | **37** | **37** | **863** | **0%** | **0** | **54** | **0%** |
| dwb_local_planner_hpp | 0 | 5 | 5 | 244 | 0% | 0 | 14 | 0% |
| exceptions_hpp | 0 | 3 | 3 | 74 | 0% | 0 | 4 | 0% |
| illegal_trajectory_tracker_hpp | 0 | 6 | 6 | 80 | 0% | 0 | 6 | 0% |
| publisher_hpp | 0 | 1 | 1 | 136 | 0% | 0 | 4 | 0% |
| trajectory_critic_hpp | 0 | 21 | 21 | 190 | 0% | 0 | 26 | 0% |
| trajectory_generator_hpp | 0 | 1 | 1 | 139 | 0% | 0 | 0 |  |
| **src.navigation2.nav2_dwb_controller_plugin.dwb_core.src** | **38** | **542** | **580** | **1110** | **6.5%** | **30** | **1292** | **2.3%** |
| dwb_local_planner_cpp | 1 | 302 | 303 | 552 | 0.3% | 3 | 870 | 0.3% |
| illegal_trajectory_tracker_cpp | 0 | 24 | 24 | 80 | 0% | 0 | 32 | 0% |
| publisher_cpp | 0 | 213 | 213 | 369 | 0% | 0 | 352 | 0% |
| trajectory_utils_cpp | 37 | 3 | 40 | 109 | 92.5% | 27 | 38 | 71% |
| **src.navigation2.nav2_dwb_controller_plugin.dwb_critics.include.dwb_critics** | **55** | **17** | **72** | **1125** | **76.3%** | **10** | **22** | **45.4%** |
| base_obstacle_hpp | 1 | 0 | 1 | 84 | 100% | 0 | 0 |  |
| goal_align_hpp | 0 | 2 | 2 | 68 | 0% | 0 | 0 |  |
| goal_dist_hpp | 0 | 1 | 1 | 64 | 0% | 0 | 0 |  |
| line_iterator_hpp | 50 | 0 | 50 | 151 | 100% | 10 | 10 | 100% |
| map_grid_hpp | 0 | 7 | 7 | 142 | 0% | 0 | 2 | 0% |
| obstacle_footprint_hpp | 1 | 1 | 2 | 100 | 50% | 0 | 0 |  |
| oscillation_hpp | 0 | 2 | 2 | 162 | 0% | 0 | 10 | 0% |
| path_align_hpp | 0 | 2 | 2 | 74 | 0% | 0 | 0 |  |
| path_dist_hpp | 0 | 1 | 1 | 54 | 0% | 0 | 0 |  |
| prefer_forward_hpp | 2 | 0 | 2 | 66 | 100% | 0 | 0 |  |
| rotate_to_goal_hpp | 0 | 1 | 1 | 101 | 0% | 0 | 0 |  |
| twirling_hpp | 1 | 0 | 1 | 59 | 100% | 0 | 0 |  |
| **src.navigation2.nav2_dwb_controller_plugin.dwb_critics.src** | **134** | **325** | **459** | **1417** | **29.1%** | **171** | **780** | **21.9%** |
| alignment_util_cpp | 6 | 0 | 6 | 51 | 100% | 0 | 0 |  |
| base_obstacle_cpp | 34 | 7 | 41 | 117 | 82.9% | 38 | 51 | 74.5% |
| goal_align_cpp | 1 | 18 | 19 | 86 | 5.2% | 3 | 24 | 12.5% |
| goal_dist_cpp | 1 | 26 | 27 | 106 | 3.7% | 3 | 56 | 5.3% |
| map_grid_cpp | 0 | 85 | 85 | 189 | 0% | 0 | 142 | 0% |
| obstacle_footprint_cpp | 55 | 7 | 62 | 165 | 88.7% | 48 | 77 | 62.3% |
| oscillation_cpp | 1 | 86 | 87 | 234 | 1.1% | 3 | 132 | 2.2% |
| path_align_cpp | 1 | 23 | 24 | 95 | 4.1% | 3 | 24 | 12.5% |
| path_dist_cpp | 1 | 22 | 23 | 95 | 4.3% | 3 | 98 | 3% |
| prefer_forward_cpp | 25 | 1 | 26 | 88 | 96.1% | 58 | 82 | 70.7% |
| rotate_to_goal_cpp | 1 | 49 | 50 | 135 | 2% | 3 | 78 | 3.8% |
| twirling_cpp | 8 | 1 | 9 | 56 | 88.8% | 9 | 16 | 56.2% |
| **src.navigation2.nav2_dwb_controller_plugin.dwb_plugins.include.dwb_plugins** | **57** | **7** | **64** | **702** | **89%** | **124** | **162** | **76.5%** |
| kinematic_parameters_hpp | 18 | 0 | 18 | 138 | 100% | 27 | 27 | 100% |
| limited_accel_generator_hpp | 1 | 0 | 1 | 78 | 100% | 8 | 8 | 100% |
| one_d_velocity_iterator_hpp | 34 | 3 | 37 | 170 | 91.8% | 68 | 104 | 65.3% |
| standard_traj_generator_hpp | 1 | 4 | 5 | 172 | 20% | 21 | 23 | 91.3% |
| velocity_iterator_hpp | 1 | 0 | 1 | 62 | 100% | 0 | 0 |  |
| xy_theta_iterator_hpp | 2 | 0 | 2 | 82 | 100% | 0 | 0 |  |
| **src.navigation2.nav2_dwb_controller_plugin.dwb_plugins.src** | **313** | **6** | **319** | **706** | **98.1%** | **361** | **521** | **69.2%** |
| kinematic_parameters_cpp | 129 | 1 | 130 | 226 | 99.2% | 176 | 235 | 74.8% |
| limited_accel_generator_cpp | 24 | 0 | 24 | 98 | 100% | 36 | 80 | 45% |
| standard_traj_generator_cpp | 96 | 4 | 100 | 228 | 96% | 82 | 119 | 68.9% |
| xy_theta_iterator_cpp | 64 | 1 | 65 | 154 | 98.4% | 67 | 87 | 77% |
| **src.navigation2.nav2_dwb_controller_plugin.nav_2d_utils.src** | **70** | **64** | **134** | **386** | **52.2%** | **38** | **188** | **20.2%** |
| conversions_cpp | 34 | 47 | 81 | 187 | 41.9% | 13 | 39 | 33.3% |
| path_ops_cpp | 25 | 1 | 26 | 84 | 96.1% | 12 | 14 | 85.7% |
| tf_help_cpp | 11 | 16 | 27 | 115 | 40.7% | 13 | 135 | 9.6% |
| **src.navigation2.nav2_lifecycle_manager.include.nav2_lifecycle_manager** | **1** | **0** | **1** | **237** | **100%** | **1** | **1** | **100%** |
| lifecycle_manager_hpp | 1 | 0 | 1 | 237 | 100% | 1 | 1 | 100% |
| **src.navigation2.nav2_lifecycle_manager.src** | **296** | **30** | **326** | **674** | **90.7%** | **333** | **781** | **42.6%** |
| lifecycle_manager_client_cpp | 46 | 5 | 51 | 136 | 90.1% | 42 | 214 | 19.6% |
| lifecycle_manager_cpp | 243 | 25 | 268 | 510 | 90.6% | 284 | 553 | 51.3% |
| main_cpp | 7 | 0 | 7 | 28 | 100% | 7 | 14 | 50% |
| **src.navigation2.nav2_map_server.include.nav2_map_server** | **2** | **0** | **2** | **114** | **100%** | **2** | **3** | **66.6%** |
| map_io_hpp | 2 | 0 | 2 | 114 | 100% | 2 | 3 | 66.6% |
| **src.navigation2.nav2_map_server.src** | **253** | **33** | **286** | **654** | **88.4%** | **664** | **1629** | **40.7%** |
| map_io_cpp | 240 | 31 | 271 | 602 | 88.5% | 652 | 1614 | 40.3% |
| map_mode_cpp | 13 | 2 | 15 | 52 | 86.6% | 12 | 15 | 80% |
| **src.navigation2.nav2_map_server.src.costmap_filter_info** | **45** | **9** | **54** | **147** | **83.3%** | **80** | **169** | **47.3%** |
| costmap_filter_info_server_cpp | 45 | 0 | 45 | 115 | 100% | 80 | 113 | 70.7% |
| main_cpp | 0 | 9 | 9 | 32 | 0% | 0 | 56 | 0% |
| **src.navigation2.nav2_map_server.src.map_saver** | **167** | **10** | **177** | **455** | **94.3%** | **259** | **632** | **40.9%** |
| main_cli_cpp | 62 | 4 | 66 | 181 | 93.9% | 76 | 182 | 41.7% |
| main_server_cpp | 8 | 0 | 8 | 32 | 100% | 9 | 15 | 60% |
| map_saver_cpp | 97 | 6 | 103 | 242 | 94.1% | 174 | 435 | 40% |
| **src.navigation2.nav2_map_server.src.map_server** | **98** | **3** | **101** | **287** | **97%** | **152** | **285** | **53.3%** |
| main_cpp | 7 | 0 | 7 | 30 | 100% | 10 | 16 | 62.5% |
| map_server_cpp | 91 | 3 | 94 | 257 | 96.8% | 142 | 269 | 52.7% |
| **src.navigation2.nav2_navfn_planner.include.nav2_navfn_planner** | **0** | **4** | **4** | **234** | **0%** | **0** | **4** | **0%** |
| navfn_planner_hpp | 0 | 4 | 4 | 234 | 0% | 0 | 4 | 0% |
| **src.navigation2.nav2_navfn_planner.src** | **108** | **549** | **657** | **1585** | **16.4%** | **111** | **1159** | **9.5%** |
| navfn_cpp | 54 | 360 | 414 | 1032 | 13% | 25 | 674 | 3.7% |
| navfn_planner_cpp | 54 | 189 | 243 | 553 | 22.2% | 86 | 485 | 17.7% |
| **src.navigation2.nav2_planner.src** | **36** | **266** | **302** | **694** | **11.9%** | **66** | **1004** | **6.5%** |
| main_cpp | 0 | 7 | 7 | 29 | 0% | 0 | 18 | 0% |
| planner_server_cpp | 36 | 259 | 295 | 665 | 12.2% | 66 | 986 | 6.6% |
| **src.navigation2.nav2_smoother.include.nav2_smoother** | **53** | **5** | **58** | **372** | **91.3%** | **31** | **42** | **73.8%** |
| savitzky_golay_smoother_hpp | 5 | 0 | 5 | 108 | 100% | 2 | 4 | 50% |
| simple_smoother_hpp | 2 | 3 | 5 | 132 | 40% | 4 | 10 | 40% |
| smoother_utils_hpp | 46 | 2 | 48 | 132 | 95.8% | 25 | 28 | 89.2% |
| **src.navigation2.nav2_smoother.src** | **368** | **11** | **379** | **786** | **97%** | **470** | **952** | **49.3%** |
| main_cpp | 0 | 7 | 7 | 29 | 0% | 0 | 18 | 0% |
| nav2_smoother_cpp | 163 | 4 | 167 | 338 | 97.6% | 287 | 620 | 46.2% |
| savitzky_golay_smoother_cpp | 97 | 0 | 97 | 198 | 100% | 54 | 90 | 60% |
| simple_smoother_cpp | 108 | 0 | 108 | 221 | 100% | 129 | 224 | 57.5% |
| **src.navigation2.nav2_util.include.nav2_util** | **287** | **49** | **336** | **1759** | **85.4%** | **376** | **773** | **48.6%** |
| execution_timer_hpp | 5 | 0 | 5 | 52 | 100% | 0 | 0 |  |
| geometry_utils_hpp | 18 | 4 | 22 | 185 | 81.8% | 8 | 8 | 100% |
| lifecycle_node_hpp | 3 | 3 | 6 | 212 | 50% | 2 | 22 | 9% |
| lifecycle_utils_hpp | 6 | 0 | 6 | 82 | 100% | 2 | 4 | 50% |
| node_utils_hpp | 22 | 4 | 26 | 176 | 84.6% | 36 | 91 | 39.5% |
| odometry_utils_hpp | 1 | 0 | 1 | 102 | 100% | 5 | 5 | 100% |
| service_client_hpp | 28 | 10 | 38 | 158 | 73.6% | 46 | 143 | 32.1% |
| simple_action_server_hpp | 163 | 28 | 191 | 613 | 85.3% | 222 | 444 | 50% |
| validate_messages_hpp | 41 | 0 | 41 | 179 | 100% | 55 | 56 | 98.2% |
| **src.navigation2.nav2_util.src** | **278** | **144** | **422** | **1127** | **65.8%** | **233** | **749** | **31.1%** |
| costmap_cpp | 0 | 100 | 100 | 266 | 0% | 0 | 109 | 0% |
| lifecycle_bringup_commandline_cpp | 16 | 0 | 16 | 47 | 100% | 8 | 11 | 72.7% |
| lifecycle_node_cpp | 54 | 0 | 54 | 129 | 100% | 66 | 109 | 60.5% |
| lifecycle_service_client_cpp | 35 | 7 | 42 | 102 | 83.3% | 26 | 121 | 21.4% |
| lifecycle_utils_cpp | 20 | 0 | 20 | 101 | 100% | 8 | 24 | 33.3% |
| node_thread_cpp | 18 | 0 | 18 | 47 | 100% | 11 | 16 | 68.7% |
| node_utils_cpp | 34 | 0 | 34 | 92 | 100% | 32 | 35 | 91.4% |
| odometry_utils_cpp | 64 | 0 | 64 | 121 | 100% | 42 | 54 | 77.7% |
| robot_utils_cpp | 23 | 35 | 58 | 174 | 39.6% | 33 | 261 | 12.6% |
| string_utils_cpp | 14 | 2 | 16 | 48 | 87.5% | 7 | 9 | 77.7% |
| **src.navigation2.nav2_velocity_smoother.src** | **233** | **13** | **246** | **449** | **94.7%** | **356** | **590** | **60.3%** |
| main_cpp | 0 | 7 | 7 | 28 | 0% | 0 | 18 | 0% |
| velocity_smoother_cpp | 233 | 6 | 239 | 421 | 97.4% | 356 | 572 | 62.2% |
| **src.navigation2.nav2_voxel_grid.include.nav2_voxel_grid** | **98** | **32** | **130** | **456** | **75.3%** | **59** | **118** | **50%** |
| voxel_grid_hpp | 98 | 32 | 130 | 456 | 75.3% | 59 | 118 | 50% |
| **src.navigation2.nav2_voxel_grid.src** | **96** | **9** | **105** | **259** | **91.4%** | **81** | **177** | **45.7%** |
| voxel_grid_cpp | 96 | 9 | 105 | 259 | 91.4% | 81 | 177 | 45.7% |
| **src.navigation2.nav2_waypoint_follower.src** | **69** | **124** | **193** | **385** | **35.7%** | **118** | **809** | **14.5%** |
| main_cpp | 0 | 7 | 7 | 28 | 0% | 0 | 18 | 0% |
| waypoint_follower_cpp | 69 | 117 | 186 | 357 | 37% | 118 | 791 | 14.9% |

