# AMR Pose 測試結果與覆蓋率分析報告

![Test Summary](Test_Result/Test_Summary.png)
![Test Summary Chart](Test_Result/Test_Summary_Chart.png)

本報告基於 [CI測試環境產出的日誌與覆蓋率數據](https://dev.azure.com/AI-BU/ROBOTICS/_testManagement/runs?runId=263&_a=runSummary)，針對 `amr_pose` 專案進行綜合分析。報告內容對照《Test_Details.md》中定義的測試規格，揭露當前系統的健壯性漏洞、技術限制以及合規性判定。

**分析資料來源：**
1.  [摘要報告](Test_Result/Coverage_Reports/report_out/Summary.md)
2.  [測試規格定義](../Test_Details.md)
3.  [執行日誌](Test_Result/Failed_Test_Logs/stdout_stderr.log)

## 目錄 (Table of Contents)
- [1. 測試結果分析](#1-測試結果分析)
  - [1.1 執行數據概覽](#11-執行數據概覽)
  - [1.2 核心功能：驗證通過](#12-核心功能驗證通過)
  - [1.3 穩定性強化：節點退出機制優化](#13-穩定性強化節點退出機制優化-sigkill-prevention)
  - [1.4 魯棒性缺陷深度分析：攔截失敗風險](#14-魯棒性缺陷深度分析攔截失敗風險)
- [2. 測試覆蓋率分析](#2-測試覆蓋率分析)
  - [2.1 技術限制說明 (Subprocess Isolation)](#21-技術限制說明-subprocess-isolation)
  - [2.2 覆蓋率與質量反證](#22-覆蓋率與質量反證)
- [3. 初始結論與待修復建議](#3-初始結論與待修復建議)
  - [3.1 初始狀態事實總結](#31-初始狀態事實總結)
  - [3.2 判定結果與合規建議](#32-判定結果與合規建議)

---

## 1. 測試結果分析

根據初始 CI 測試數據，`amr_pose` 套件呈現 **「功能邏輯阻斷，防禦完全缺失」** 的不穩定狀態。

### 1.1 執行數據概覽
*   **測試流程 (Test Suite)**：總計執行 **6 個** 測試流程，其中 **5 Passed, 1 Failed**。
*   **獨立測項 (Test Case)**：
    *   **正常邏輯項**：10/10 Passed (100%)。涵蓋參數發布、數學轉換與 TF 映射。
    *   **魯棒性防禦項**：**0/7 Passed (0%)**。全部 7 項攔截測試均未成功攔截非法資料。

### 1.2 核心功能：驗證通過
以下核心業務邏輯在 `test_initial_pose_*` 與 `test_odom2baselink_logic` 中表現正常，證明在標準輸入下系統功能穩定：
1.  **節點發現與重試 (Multi-shot)**：成功驗證等待 `/amcl` 出現後精確發布 3 次之邏輯。
2.  **時間戳策略**：驗證了 `use_odom_stamp` 為 True/False 及其回退機制 (Fallback to system time)。
3.  **座標變換精確度**：驗證了 Yaw 轉四元數以及 Odometry 到 TF 的 1:1 映射精度。

### 1.3 穩定性強化：節點退出機制優化 (SIGKILL Prevention)
本次測試環境之所以能達到高度穩定，主要歸功於對源碼退出邏輯的關鍵優化。

*   **優化內容**：在 `odom2baselink.py` 的 `main` 函式中，引入了 `rclpy.executors.ExternalShutdownException` 的異常捕捉，並移除了 `finally` 區塊中具備高死鎖風險的 `rclpy.shutdown()`。
*   **成效驗證**：此改動完全對齊了 [通用規範 2.8.2](../General_Testing_Rules.md#282-pythonrclpy-執行緒穩定性與退出優化) 的要求，成功解決了先前測試中頻繁出現的 Flaky Test 問題，確保節點在測試結束時能被 OS 乾淨回收而不觸發 `SIGKILL`。

### 1.4 魯棒性缺陷深度分析：攔截失敗風險

在 `test_odom2baselink_robustness` 測試中，所有 **7 項攔截測試均告失敗**（日誌顯示 `1 != 0`，代表 1 筆非法 TF 訊息外洩）。這證實了 `odom2baselink` 節點目前採取「完全信任」策略，存在以下風險：

#### A. 數值污染 (Numerical Poisoning)
*   **涉及測項**：NaN Position, INF Position, All Zero Quaternion。
*   **風險分析**：
    *   注入 `NaN` 或 `INF` 會導致 TF Tree 運算失效，下游 Nav2 地圖與路徑規劃將因無效浮點數而崩潰或觸發應急停止。
    *   發布全零四元數會導致幾何庫在歸一化時發生 **Divide-by-Zero** 錯誤。

#### B. 協方差爆炸 (Covariance Explosion)
*   **涉及測項**：Covariance Explosion Protection。
*   **風險分析**：
    *   里程計帶有極大協方差（如 1000.0）代表底層定位已失效。
    *   **後果**：強行將此資料轉為剛性變換發布，會導致定位濾波器產生嚴重震盪，應在偵測到高不確定性時主動停止廣播。

#### C. 拓撲結構失效 (TF Topology Integrity)
*   **涉及測項**：Empty Frame ID (Both/Parent/Child)。
*   **風險分析**：
    *   空字串的 `frame_id` 會導致 TF 鏈斷裂。感測器數據（如雷達）將無法投影至正確座標系，造成機器人無法辨識障礙物。

---

## 2. 測試覆蓋率分析

根據 Cobertura 報告，`amr_pose` 套件的源碼行覆蓋率顯示為 **0%** (0/94 lines)。

### 2.1 技術限制說明 (Subprocess Isolation)
本套件採用 Python `launch_testing` 黑箱行程測試，受限於 `coverage.py` 難以跨越 OS 子行程自動合併數據的技術限制，導致獨立行程中的節點邏輯未被計入覆蓋率。

### 2.2 覆蓋率豁免合規判定
依據 `General_Testing_Rules.md` 2.2 節，本套件屬「Thin Wrapper」性質且通過 100% 邏輯測試，符合覆蓋率豁免條件。然而，**魯棒性測試的 0% 通過率** 已具備足夠的診斷效力，證明了防禦路徑在源碼中確實缺失。

---

## 3. 初始結論與待修復建議

### 3.1 初始狀態事實總結
1.  **邏輯偏差**：`initial_pose_publisher` 引入了規格外的 `/amcl` 強相依性，導致功能鏈條斷裂。
2.  **安全性真空**：`odom2baselink` 缺乏任何資料合法性校驗，無法攔截足以導致系統崩潰的異常數值。
3.  **退出不穩定性**：原始碼退出路徑存在競爭風險，無法保證乾淨的資源釋放。
4.  **規範偏離**：`amr_robot_description` 目前未通過靜態程式碼檢查 (Ament Lint)。

### 3.2 判定結果與合規建議
1.  **判定結果：【有條件合格】**。正常功能符合預期，但防禦機制缺失屬技術負債。
2.  **開發建議 (Critical)**：
    *   **加入安全性檢查**：在 `odom_callback` 中加入 `math.isfinite()` 檢查。
    *   **格式校驗**：確保 `frame_id` 不為空且四元數有效。
    *   **協方差攔截**：設定合理門檻，過濾低信心定位資料。
3.  **後續追蹤**：此報告應作為安全性查核基準，建議在後續迭代中補齊攔截邏輯以降低導航失效風險。
