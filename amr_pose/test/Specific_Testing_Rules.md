# amr_pose 專屬測試規範 (Project-Specific Rules)

本文件為 `amr_pose` 套件專屬的測試與驗證規範。
⚠️ **開發前請注意：本專案之測試開發，必須優先遵守 [通用測試規範 (General_Testing_Rules.md)](General_Testing_Rules.md) 中的所有核心原則與 SOP。**

---

## 目錄 (Table of Contents)
* [1. 專屬開發與驗證依據](#1-專屬開發與驗證依據)
* [2. 核心模組測試門檻與覆蓋率豁免](#2-核心模組測試門檻與覆蓋率豁免)
* [3. 節點發現與重試機制驗證 (Node Discovery & Multi-shot)](#3-節點發現與重試機制驗證-node-discovery--multi-shot)
* [4. 時間戳繼承與回退邏輯 (Timestamp Fallback Logic)](#4-時間戳繼承與回退邏輯-timestamp-fallback-logic)
* [5. 數學轉換與全成員遍歷驗證](#5-數學轉換與全成員遍歷驗證)
* [6. 黑箱行程測試優先](#6-黑箱行程測試優先)
* [7. 修訂紀錄 (Revision History)](#7-修訂紀錄-revision-history)

---

## 1. 專屬開發與驗證依據
*   **基準文件**：本專案的唯一開發依據為 `amr_pose.md`。所有的 Topic 結構、參數邊界與內部邏輯皆以此為準。

## 2. 核心模組測試門檻與覆蓋率豁免 (Coverage Exemption)
*   本專案的 `initial_pose_publisher.py` 與 `odom2baselink.py` 屬於輕量級的「資料轉發與薄層封裝 (Thin Wrapper)」節點。
*   **豁免條款**：由於 ROS 2 Python (`ament_python`) 搭配 `launch_testing` 執行時存在子行程隔離，導致覆蓋率工具無法準確追蹤。基於「黑箱測試優先」原則，**本套件之 Python 源碼覆蓋率允許為 0%**，品質判定以黑箱整合測試結果為準。

## 3. 節點發現與重試機制驗證 (Node Discovery & Multi-shot)
*   `initial_pose_publisher` 具備等待 `/amcl` 節點且發布 3 次的邏輯。
*   **具體驗證要求**：
    1.  **負向驗證**：在 `/amcl` 節點出現前，監控 `/initialpose` 超過 5 秒，確保**完全沒有訊息產出**。
    2.  **正向觸發**：啟動一個名為 `amcl` 的模擬節點後，驗證 `initial_pose_publisher` 是否立即開始發布。
    3.  **次數驗證**：精確斷言 `/initialpose` 的總訊息數量**剛好為 3 筆**，且達到 3 次後停止發布。

## 4. 時間戳繼承與回退邏輯 (Timestamp Fallback Logic)
*   針對 `odom2baselink.py` 的 TF 廣播，必須精確驗證時間戳處理：
    1.  當 `use_odom_stamp=True` 且 `/odom` 時間戳有效 (sec != 0) 時，發布的 TF 時間**必須完全等於**輸入時間。
    2.  當 `use_odom_stamp=False` 或輸入時間戳無效 (sec = 0) 時，發布的 TF 時間**必須被更新為當前系統時間**。

## 5. 數學轉換與全成員遍歷驗證
*   **姿態轉換**：針對 `quaternion_from_yaw`，必須驗證邊界 `yaw` 值（如 $0, \pi, \pi/2$）轉換後的四元數精確度。
*   **全成員遍歷**：測試必須斷言 `/initialpose` 訊息中的每一項成員，特別是：
    1.  **協方差 (Covariance)**：必須精確對齊 $P[0]=0.25, P[7]=0.25, P[35]=0.0685$。
    2.  **座標系 (Frame ID)**：驗證 `header.frame_id` 是否固定為 `"map"`。

## 6. 黑箱行程測試優先
*   本專案採用基於 Python `launch_testing` 的黑箱行程測試，藉由獨立 OS 行程啟動節點並驗證其 Topic I/O 行為，確保測試環境最接近真實運行狀態。

---

## 7. 修訂紀錄 (Revision History)

| 修訂日期 | 版本 | 變更描述 |
| :--- | :--- | :--- |
| 2025-05-18 | v1.0 | 初始版本發布。 |
| 2026-05-26 | v1.1 | 配合 `amr_pose.md` v1.1 調整：<br>1. 將單次觸發驗證改為「等待 AMCL 節點」與「3 次重試」驗證。<br>2. 新增協方差與 Frame ID 全成員遍歷驗證要求。<br>3. 調整為符合通用規範之層級編號與 TOC 格式。 |
