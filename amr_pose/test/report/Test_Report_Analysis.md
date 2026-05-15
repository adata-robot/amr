# AMR Pose 測試結果與覆蓋率分析報告

![Test Summary](Test_Result/Test_Summary.png)
![Test Summary Chart](Test_Result/Test_Summary_Chart.png)

本報告基於 [CI測試環境產出的日誌與覆蓋率數據](https://dev.azure.com/AI-BU/ROBOTICS/_testManagement/runs?runId=183&_a=runSummary)，針對 `amr_pose` 專案進行綜合分析。報告內容對照《Test_Details.md》中定義的測試規格，揭露當前系統的健壯性漏洞、技術限制以及合規性判定。

**分析資料來源：**
1.  [摘要報告](Test_Result/Coverage_Reports/report_out/Summary.md)
2.  [測試規格定義](../Test_Details.md)
3.  [執行日誌](Test_Result/Failed_Test_Logs/stdout_stderr.log)

## 目錄 (Table of Contents)
- [1. 測試結果分析](#1-測試結果分析)
  - [1.1 執行數據概覽](#11-執行數據概覽)
  - [1.2 核心功能：驗證通過](#12-核心功能驗證通過)
  - [1.3 魯棒性缺陷深度分析：攔截失敗風險](#13-魯棒性缺陷深度分析攔截失敗風險)
- [2. 測試覆蓋率分析](#2-測試覆蓋率分析)
  - [2.1 技術限制說明 (Subprocess Isolation)](#21-技術限制說明-subprocess-isolation)
  - [2.2 覆蓋率豁免合規判定](#22-覆蓋率豁免合規判定)
- [3. 結論與建議](#3-結論與建議)

---

## 1. 測試結果分析

根據 CI 測試執行數據，`amr_pose` 套件呈現 **「功能正常，但防禦缺失」** 的狀態。

### 1.1 執行數據概覽
*   **測試流程 (Test Suite)**：總計執行 **5 個** 測試流程，其中 **4 Passed, 1 Failed**。
*   **獨立測項 (Test Case)**：
    *   **正常邏輯項**：4/4 Passed (100%)。
    *   **魯棒性防禦項**：**0/7 Passed (0%)**。

### 1.2 核心功能：驗證通過
以下核心業務邏輯在 `test_initial_pose_default`、`test_odom2baselink_logic` 等測項中表現正常，證明在標準輸入下系統功能穩定：
1.  **參數載入**：能正確讀取並應用 YAML 或命令行傳入的姿態參數。
2.  **空間轉換**：里程計資料能正確映射為 TF 座標變換。
3.  **單次發布**：初始姿態發布的 Single-shot 狀態維護邏輯正確。

### 1.3 魯棒性缺陷深度分析：攔截失敗風險

在 `test_odom2baselink_robustness` 測試中，所有 **7 項攔截測試均告失敗**。這代表 `odom2baselink` 節點目前對輸入資料採取「完全信任」策略，這將對導航系統產生以下三大風險：

#### A. 數值污染 (Numerical Poisoning)
*   **涉及測項**：NaN Position, INF Position, All Zero Quaternion。
*   **風險分析**：
    *   當注入 `NaN` 或 `INF` 到 TF Tree 時，所有依賴此變換的座標轉換（如 `lookupTransform`）都將回傳無效浮點數。
    *   **連鎖反應**：下游的 Costmap（代價地圖）會產生大範圍黑洞或消失，導航算法（如 Nav2）可能會因為無法計算有效的導航路徑而觸發緊急停止或直接崩潰。
    *   **四元數失效**：若發布全零四元數，代表朝向向量模長為 0，這會導致幾何庫在進行矩陣歸一化時觸發 **Divide-by-Zero** 異常。

#### B. 協方差爆炸 (Covariance Explosion)
*   **涉及測項**：Covariance Explosion Protection。
*   **風險分析**：
    *   里程計數據帶有極大協方差（如 1000.0）代表底層驅動已失去定位信心（例如輪子打滑、編碼器失效）。
    *   **後果**：若 `odom2baselink` 依然強行將此資料轉為「剛性變換 (Rigid Transform)」發布至 TF，會導致定位濾波器（如 EKF, AMCL）產生嚴重的狀態震盪。系統應該在此時停止發布，讓導航系統進入「定位遺失 (Lost)」狀態而非誤導系統。

#### C. 拓撲結構失效 (TF Topology Integrity)
*   **涉及測項**：Empty Frame ID (Both/Parent/Child)。
*   **風險分析**：
    *   ROS 2 的 TF 系統嚴格依賴 `frame_id` 的字串匹配。發布空字串或無效的 ID 會導致 TF Tree 出現「孤島節點」或「斷裂鏈」。
    *   **後果**：當 `header.frame_id` 為空時，Rviz2 將無法渲染任何與該機器人相關的連結。更嚴重的是，感測器數據（如 Lidar）將無法正確投影到地圖座標系，導致機器人「失明」，無法辨識障礙物。

---

## 2. 測試覆蓋率分析

根據 Cobertura 報告，本次源碼行覆蓋率顯示為 **0%**。

### 2.1 技術限制說明 (Subprocess Isolation)
本套件採用「黑箱行程測試」，受限於 Python 子行程隔離技術限制，覆蓋率工具無法追蹤獨立行程中的節點邏輯。基於「Thin Wrapper」不應撰寫冗餘單元測試之原則，此 0% 屬技術性殘留。

### 2.2 覆蓋率豁免合規判定
依據 `General_Testing_Rules.md` 2.2 節豁免條款，本套件品質判定應結合黑箱測試。雖然覆蓋率數據缺失，但透過 **魯棒性測試的失敗反證**，我們反而達成了一種「邊界路徑探測」，證明了攔截邏輯在源碼中確實缺失。

---

## 3. 結論與建議

1.  **判定結果：【有條件合格】**。正常功能運作無誤，但防禦機制亟待加強。
2.  **開發建議 (Critical)**：
    *   **加入數值檢查**：在 `odom_callback` 中加入 `math.isfinite()` 檢查所有位置與姿態。
    *   **檢查四元數合法性**：確保 $x^2+y^2+z^2+w^2 \approx 1.0$。
    *   **強制 ID 檢查**：若 `frame_id` 為空，應立即拋棄該訊息並印出 `ERROR` 日誌。
    *   **協方差門檻**：設定合理的協方差上限，超過門檻則停止 TF 廣播。
3.  **後續追蹤**：魯棒性測試的失敗應作為 Bug 被追蹤，直到開發者補齊防禦代碼並通過測試為止。
