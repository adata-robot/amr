# amr_pose 開發文件

本文件為 `amr_pose` 套件的正式規格說明書，定義了套件內節點的介面、參數與核心邏輯，作為開發與測試的唯一基準。

## 1. Project Introduction
本套件 `amr_pose` 負責機器人姿態相關的輔助功能。主要包含兩個核心功能：
1.  **初始姿態發布**：根據參數設定，在系統啟動後向導航系統發布一次性的初始位置（Initial Pose）。
2.  **座標轉換廣播 (Odom TF)**：將里程計（Odometry）訊息轉換為 TF 變換，維護 `odom` 到 `base_link` 的坐標關係。

### a. Package & File Structure
```
amr_pose/
├── amr_pose/
│   ├── __init__.py
│   ├── initial_pose_publisher.py  # 初始位置發布節點
│   └── odom2baselink.py           # Odometry 轉 TF 節點
├── launch/
│   └── amr_pose.launch.py         # 統一啟動檔
├── setup.py
├── setup.cfg
└── package.xml
```

### b. Component Interaction Diagram

本套件包含兩個獨立運作的節點，以下分別展示其互動架構：

**1. 初始姿態發布節點 (`initial_pose_publisher`)**
```text
+-------------------------------------------------------------+
|                   initial_pose_publisher                    |
|                                                             |
|  +-------------------------------------------------------+  |
|  | [ ROS 2 Parameters ]                                  |  |
|  |  - x (double), y (double), yaw (double)               |  |
|  +---------------------------+---------------------------+  |
|                              |                              |
|  +---------------------------v---------------------------+  |
|  | [ Internal Logic ]                                    |  |
|  |  1. Start 2.0s Timer                                  |  |
|  |  2. Calculate Quaternion from Yaw                     |  |
|  |  3. Trigger 'publish_initial_pose' (Single-shot)      |  |
|  +---------------------------+---------------------------+  |
|                              |                              |
+------------------------------+------------------------------+
                               |
                               | /initialpose
                               | (geometry_msgs/msg/PoseWithCovarianceStamped)
                               v
               +-------------------------------+
               |    Navigation Stack (Nav2)    |
               |       (/amcl 等定位節點)       |
               +-------------------------------+
```

**2. 里程計轉 TF 節點 (`odom_tf_publisher`)**
```text
               +-------------------------------+
               |    Odometry Source (Driver)   |
               | (e.g., Robot Base Controller) |
               +---------------+---------------+
                               |
                               | /odom
                               | (nav_msgs/msg/Odometry)
                               v
+-------------------------------------------------------------+
|                      odom_tf_publisher                      |
|                                                             |
|  +-------------------------------------------------------+  |
|  | [ ROS 2 Parameters ]                                  |  |
|  |  - frame_id, child_frame_id                           |  |
|  |  - use_odom_stamp (bool)                              |  |
|  +---------------------------+---------------------------+  |
|                              |                              |
|  +---------------------------v---------------------------+  |
|  | [ Internal Logic (odom_callback) ]                    |  |
|  |  1. Receive position & orientation from /odom         |  |
|  |  2. Timestamp Logic:                                  |  |
|  |     - If use_odom_stamp=True & sec!=0 -> Use Odom time|  |
|  |     - Else -> Use System get_clock().now()            |  |
|  |  3. Broadcast TF via tf2_ros                          |  |
|  +---------------------------+---------------------------+  |
|                              |                              |
+------------------------------+------------------------------+
                               |
                               | /tf
                               | (tf2_msgs/msg/TFMessage)
                               v
               +-------------------------------+
               |        ROS 2 TF Tree          |
               | (Transforms odom -> base_link)|
               +-------------------------------+
```

## 2. ROS Topics and Messages

### a) Subscribed Topics
*   **/odom** (nav_msgs/msg/Odometry)
    *   由 `odom_tf_publisher` 訂閱，提供機器人目前的位置與姿態數據。

### b) Published Topics
*   **/initialpose** (geometry_msgs/msg/PoseWithCovarianceStamped)
    *   由 `initial_pose_publisher` 發布，用於提供導航系統的初始定位參考。
*   **/tf** (tf2_msgs/msg/TFMessage)
    *   由 `odom_tf_publisher` 廣播，維護 `odom` -> `base_link` 的坐標變換。

## 3. Node Details

### `initial_pose_publisher.py`
*   **Purpose**: 在系統啟動 2 秒後，自動發布一筆預設的初始姿態，避免手動在 RViz 設定。
*   **Parameters**:
    | 參數名稱 | 型別 | 預設值 | 說明 |
    | :--- | :--- | :--- | :--- |
    | `x` | double | 0.0 | 初始位置 X 座標 (公尺) |
    | `y` | double | 0.0 | 初始位置 Y 座標 (公尺) |
    | `yaw` | double | 0.0 | 初始航向角 Yaw (徑度) |
*   **Subscribed Topics**: (無)
*   **Published Topics**:
    *   `/initialpose` (geometry_msgs/msg/PoseWithCovarianceStamped)
*   **Internal Logic**:
    *   使用 `Timer` 於啟動 2 秒後觸發 `publish_initial_pose`。
    *   **Single-shot 機制**：內部維護 `self.published` 布林值，發布後即設為 `True`，後續 Timer 觸發將不再執行。
    *   **姿態轉換**：將 `yaw` 轉為四元數 ($z = \sin(yaw/2), w = \cos(yaw/2)$)。

### `odom_tf_publisher` (實作於 `odom2baselink.py`)
*   **Purpose**: 將里程計訊息橋接至 TF 系統。
*   **Parameters**:
    | 參數名稱 | 型別 | 預設值 | 說明 |
    | :--- | :--- | :--- | :--- |
    | `frame_id` | string | "odom" | 父坐標系名稱 |
    | `child_frame_id` | string | "base_link" | 子坐標系名稱 |
    | `use_odom_stamp` | boolean | True | 是否延用 Odometry 訊息內的時間戳 |
*   **Subscribed Topics**:
    *   `/odom` (nav_msgs/msg/Odometry)
*   **Published Topics**:
    *   `/tf` (tf2_msgs/msg/TFMessage)
*   **Internal Logic**:
    *   監聽 `/odom` 主題。
    *   **時間戳處理 (Critical)**:
        *   若 `use_odom_stamp` 為 `True` 且 `/odom` 訊息中的 `sec != 0`，則 TF 採用該訊息的時間。
        *   否則，TF 採用發布當下的系統時間。
    *   **轉換邏輯**: 直接映射位置與姿態，不進行額外的座標變換。
