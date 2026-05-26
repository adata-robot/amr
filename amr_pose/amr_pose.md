# amr_pose 開發文件

本文件為 `amr_pose` 套件的正式規格說明書，定義了套件內節點的介面、參數與核心邏輯，作為開發與測試的唯一基準。

---

## 目錄 (Table of Contents)
* [1. 專案簡介 (Project Introduction)](#1-專案簡介-project-introduction)
    * [1.1 套件與檔案結構 (Package & File Structure)](#11-套件與檔案結構-package--file-structure)
    * [1.2 組件互動架構 (Component Interaction Diagram)](#12-組件互動架構-component-interaction-diagram)
        * [1.2.1 初始姿態發布節點 (initial_pose_publisher)](#121-初始姿態發布節點-initial_pose_publisher)
        * [1.2.2 里程計轉 TF 節點 (odom_tf_publisher)](#122-里程計轉-tf-節點-odom_tf_publisher)
* [2. ROS 介面定義 (ROS Interface Definitions)](#2-ros-介面定義-ros-interface-definitions)
    * [2.1 訂閱主題 (Subscribed Topics)](#21-訂閱主題-subscribed-topics)
    * [2.2 發布主題 (Published Topics)](#22-發布主題-published-topics)
* [3. 節點詳細規格 (Node Details)](#3-節點詳細規格-node-details)
    * [3.1 initial_pose_publisher.py](#31-initial_pose_publisherpy)
    * [3.2 odom_tf_publisher (odom2baselink.py)](#32-odom_tf_publisher-odom2baselinkpy)
* [4. 修訂紀錄 (Revision History)](#4-修訂紀錄-revision-history)

---

## 1. 專案簡介 (Project Introduction)

本套件 `amr_pose` 負責機器人姿態相關的輔助功能。主要包含兩個核心功能：

1.  **初始姿態發布**：根據參數設定，在系統啟動且定位節點就緒後，發布初始位置（Initial Pose）。
2.  **座標轉換廣播 (Odom TF)**：將里程計（Odometry）訊息轉換為 TF 變換，維護 `odom` 到 `base_link` 的坐標關係。

### 1.1 套件與檔案結構 (Package & File Structure)

```text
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

### 1.2 組件互動架構 (Component Interaction Diagram)

### 1.2.1 初始姿態發布節點 (`initial_pose_publisher`)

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
|  |  1. 1.0s Polling Timer                                |  |
|  |  2. Wait for /amcl node to appear                     |  |
|  |  3. Calculate Quaternion & Set Covariance             |  |
|  |  4. Publish /initialpose (Up to 3 times)              |  |
|  +---------------------------+---------------------------+  |
|                              |                              |
+------------------------------+------------------------------+
                               |
                               | /initialpose
                               | (geometry_msgs/msg/PoseWithCovarianceStamped)
                               v
               +-------------------------------+
               |    Navigation Stack (Nav2)    |
               |           /nav2_amcl          |
               +-------------------------------+
```

### 1.2.2 里程計轉 TF 節點 (`odom_tf_publisher`)

```text
               +-------------------------------+
               |    Odometry Source (Driver)   |
               | (e.g., Robot Base Controller) |
               +---------------+---------------+
                               |
                               | /odom (QoS: 50)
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

---

## 2. ROS 介面定義 (ROS Interface Definitions)

### 2.1 訂閱主題 (Subscribed Topics)

*   **/odom** (nav_msgs/msg/Odometry)
    *   由 `odom_tf_publisher` 訂閱，提供機器人目前的位置與姿態數據。
    *   QoS 佇列深度：50。

### 2.2 發布主題 (Published Topics)

*   **/initialpose** (geometry_msgs/msg/PoseWithCovarianceStamped)
    *   由 `initial_pose_publisher` 發布，用於提供導航系統的初始定位參考。
*   **/tf** (tf2_msgs/msg/TFMessage)
    *   由 `odom_tf_publisher` 廣播，維護 `odom` -> `base_link` 的坐標變換。

---

## 3. 節點詳細規格 (Node Details)

### 3.1 `initial_pose_publisher.py`

*   **3.1.1 目的**：在系統啟動後，監控定位節點狀態，並自動發布多次初始姿態以確保 Nav2 成功接收。
*   **3.1.2 參數定義**：
    | 參數名稱 | 型別 | 預設值 | 說明 |
    | :--- | :--- | :--- | :--- |
    | `x` | double | 0.0 | 初始位置 X 座標 (公尺) |
    | `y` | double | 0.0 | 初始位置 Y 座標 (公尺) |
    | `yaw` | double | 0.0 | 初始航向角 Yaw (徑度) |
*   **3.1.3 內部邏輯細節**：
    1.  **節點發現機制**：使用 1.0s 定時器輪詢 `get_node_names()`，直到發現 `/amcl` 節點存在。
    2.  **重試發布機制 (Multi-shot)**：為增加成功率，節點會連續發布 **3 次** 初始姿態訊息。每次發布後增加計數器，達到 3 次後自動取消 Timer。
    3.  **座標與姿態設定**：
        *   `frame_id`：固定為 `"map"`。
        *   姿態轉換：將 `yaw` 轉為四元數 ($z = \sin(yaw/2), w = \cos(yaw/2)$)。
    4.  **協方差 (Covariance) 矩陣**：訊息中包含硬編碼的協方差值以滿足 AMCL 需求：
        *   $P[0] = 0.25$ (X 分量)
        *   $P[7] = 0.25$ (Y 分量)
        *   $P[35] = 0.0685$ (Yaw 分量)

### 3.2 `odom_tf_publisher` (實作於 `odom2baselink.py`)

*   **3.2.1 目的**：將里程計訊息橋接至 TF 系統。
*   **3.2.2 參數定義**：
    | 參數名稱 | 型別 | 預設值 | 說明 |
    | :--- | :--- | :--- | :--- |
    | `frame_id` | string | "odom" | 父坐標系名稱 |
    | `child_frame_id` | string | "base_link" | 子坐標系名稱 |
    | `use_odom_stamp` | boolean | True | 是否延用 Odometry 訊息內的時間戳 |
*   **3.2.3 內部邏輯細節**：
    1.  **時間戳處理 (Critical)**：
        *   若 `use_odom_stamp` 為 `True` 且 `/odom` 訊息中的 `sec != 0`，則 TF 採用該訊息的時間。
        *   否則（例如模擬器發出的空時間戳），則採用發布當下的系統時間。
    2.  **轉換映射**：將 `/odom` 的 `pose.pose` 直接映射至 `transform` 的位移與旋轉，不進行額外運算。

---

## 4. 修訂紀錄 (Revision History)

| 修訂日期 | 版本 | 變更描述 |
| :--- | :--- | :--- |
| 2025-05-18 | v1.0 | 發布針對初始版本的測試。 |
| 2026-05-26 | v1.1 | 配合 `initial_pose_publisher` 邏輯大幅異動：<br>1. 改為 1.0s 輪詢並等待 `/amcl` 節點。<br>2. 發布機制由 Single-shot 改為 3 次重試。<br>3. 補齊協方差 (Covariance) 與 QoS 參數規格。<br>4. 調整為符合 `General_Testing_Rules` 之編號結構與 TOC。 |
