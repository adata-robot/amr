# AMR Pose 測試結果與覆蓋率分析報告 (前期/初始狀態)

![Test Summary](Test_Result/Test_Summary.png)
![Test Summary Chart](Test_Result/Test_Summary_Chart.png)

本報告針對 `amr_pose` 套件在進行架構優化與嚴謹度升級前的初始狀態進行分析。本報告整合了 [Azure DevOps 產出的執行數據](https://dev.azure.com/AI-BU/ROBOTICS/_testManagement/runs?runId=211&_a=runSummary) 與本地日誌，旨在揭露系統初期的核心邏輯缺陷、環境依賴漏洞以及安全性缺失。

**分析資料來源：**
1.  [摘要報告](Test_Result/Coverage_Reports/report_out/Summary.md)
2.  [測試規格定義](../Test_Details.md)
3.  [執行日誌](Test_Result/Failed_Test_Logs/amr_pose/stdout_stderr.log)

## 目錄 (Table of Contents)
- [1. 測試結果分析](#1-測試結果分析)
  - [1.1 執行數據概覽](#11-執行數據概覽)
  - [1.2 核心功能：嚴重邏輯阻斷](#12-核心功能嚴重邏輯阻斷)
  - [1.3 魯棒性缺陷深度分析：攔截失敗風險](#13-魯棒性缺陷深度分析攔截失敗風險)
  - [1.4 跨套件影響：amr_robot_description 狀態](#14-跨套件影響amr_robot_description-狀態)
- [2. 測試覆蓋率分析](#2-測試覆蓋率分析)
  - [2.1 技術限制說明 (Subprocess Isolation)](#21-技術限制說明-subprocess-isolation)
  - [2.2 覆蓋率與質量反證](#22-覆蓋率與質量反證)
- [3. 初始結論與待修正建議](#3-初始結論與待修正建議)

---

## 1. 測試結果分析

根據初始 CI 測試數據，`amr_pose` 套件呈現 **「功能邏輯阻斷，防禦完全缺失」** 的不穩定狀態。

### 1.1 執行數據概覽
*   **測試流程 (Test Suite)**：總計執行 **5 個** 測試流程，其中 **1 Passed, 4 Failed** (失敗率 80%)。
*   **獨立測項 (Test Case)**：
    *   **正常邏輯項**：1/4 Passed (25%)。
    *   **魯棒性防禦項**：**0/7 Passed (0%)**。

### 1.2 核心功能：現有源碼邏輯偏移與技術推斷
日誌明確揭露了 `initial_pose_publisher` 存在規格外的行為偏移，結合源碼審閱，推論如下：
*   **現象：邏輯阻斷 (Deadlock)**：執行日誌顯示節點重複輸出 `Waiting for /amcl node...`。
*   **技術推斷**：原始碼疑似引入了基於 `1.0s` 定時器的輪詢機制，透過 `self.get_node_names()` 檢查 `/amcl` 節點是否存在。
*   **根因分析**：由於現有測試環境未提供該節點，導致 `if 'amcl' in node_names` 條件永遠不成立。此行為偏移證明原始碼已從「無條件單次發布」轉向「環境感應式重試」，但此重大異動未同步至規格書或測試配套中。

### 1.3 魯棒性缺失與架構穩定性深度推斷
實測數據與原始碼邏輯對照後，可歸納出以下深層品質漏洞：
1.  **防禦邏輯缺失之技術證實**：
    *   **證據**：所有針對 NaN、INF 與非法四元數的測試均觸發斷言錯誤（Assertion 1 != 0）。
    *   **技術推斷**：推測 `odom_callback` 在接收到資料後，直接進行賦值運算（如 `t.transform.translation.x = msg.pose.pose.position.x`），其間完全缺失了 `math.isnan()` 或 `math.isfinite()` 等基本防護邏輯。這反映出開發者採取了「信任底層輸入」的危險假設，使導航系統暴露於數值異常導致的崩潰風險中。
2.  **資源回收競爭之機制漏洞**：
    *   **證據**：日誌紀錄到 `rclpy._rclpy_pybind11.RCLError: failed to shutdown: rcl_shutdown already called`。
    *   **技術推斷**：此現象高度疑似為 `main` 函式中 `rclpy.shutdown()` 調用位置不當所致。當測試框架發送 `SIGINT` 時，ROS 2 內部的信號處理器可能已優先觸發了清理程序，隨後代碼中的顯式 `shutdown()` 造成了「重複釋放」或「資源競爭」。
    *   **推論**：這不僅是退出碼的問題，更暗示了原始碼在異常路徑處理（Exception Handling）上的嚴謹度不足，未能正確協調使用者空間與框架層級的資源銷毀順序。

### 1.4 跨套件影響：amr_robot_description 狀態
本次 CI 跑測中，`amr_robot_description` 套件同樣回報失敗。
*   **分析**：經查閱 `amr_robot_description/errors.log`，其失敗主要集中在 **Ament Lint (ament_copyright, ament_flake8)** 等靜態檢查項。
*   **判定**：此類錯誤屬程式碼風格合規性問題，暫不影響導航核心邏輯，但需在後續 Sprint 中統一修正以符合工程規範。

---

## 2. 測試覆蓋率分析

根據 Cobertura 報告，`amr_pose` 源碼行覆蓋率顯示為 **0%**。

### 2.1 技術限制說明 (Subprocess Isolation)
由於 `launch_testing` 採用獨立行程拉起節點（Subprocess），目前的覆蓋率追蹤工具（pytest-cov）受限於隔離機制，無法滲透進子行程中記錄 `initial_pose_publisher.py` 與 `odom2baselink.py` 的代碼執行路徑。

### 2.2 覆蓋率與質量反證
雖然覆蓋率數據為 0，但透過 **魯棒性測試的失敗 (Negative Assertions)**，我們成功反證了防禦性路徑在原始碼中是不存在的。這種「失敗驅動的分析」在前期階段比單純的覆蓋率數字具備更高的診斷價值。

---

## 3. 初始狀態事實總結

1.  **邏輯偏差**：`initial_pose_publisher` 引入了規格外的 `/amcl` 強相依性，導致功能鏈條斷裂。
2.  **安全性真空**：`odom2baselink` 缺乏任何資料合法性校驗，無法攔截足以導致系統崩潰的異常數值。
3.  **退出不穩定性**：原始碼退出路徑存在競爭風險，無法保證乾淨的資源釋放。
4.  **規範偏離**：`amr_robot_description` 目前未通過靜態程式碼檢查 (Ament Lint)。


