# amr_pose 專屬測試規範 (Project-Specific Rules)

本文件為 `amr_pose` 套件專屬的測試與驗證規範。
⚠️ **開發前請注意：本專案之測試開發，必須優先遵守 [通用測試規範 (General_Testing_Rules.md)](General_Testing_Rules.md) 中的所有核心原則與 SOP。**

以下條文乃是將通用規範應用於本專案「座標與姿態轉換」特性時，所延伸出的具體業務邏輯限制與檢核重點。

---

## 1. 專屬開發與驗證依據
*   **基準文件**：本專案的唯一開發依據為 `amr_pose.md`。所有的 Topic 結構與參數邊界皆以此為準。

## 2. 核心模組測試門檻與覆蓋率豁免 (Coverage Exemption)
*   本專案的 `initial_pose_publisher.py` 與 `odom2baselink.py` 屬於輕量級的「資料轉發與薄層封裝 (Thin Wrapper)」節點。
*   **豁免條款**：由於 ROS 2 Python (`ament_python`) 搭配 `launch_testing` 執行時存在子行程隔離 (Subprocess Isolation)，導致覆蓋率工具無法準確追蹤節點內部邏輯。基於「黑箱測試優先且不寫無意義之白箱測試」的原則，**本套件之 Python 源碼覆蓋率允許為 0%**，其品質判定將 100% 依賴於黑箱整合測試的結果。

## 3. 狀態持久性與單次觸發機制驗證 (Single-Shot Verification)
*   由於 `initial_pose_publisher` 內含定時器 (Timer) 且具備「單次觸發 (Single-shot)」的設計（透過 `self.published` 狀態維護）。
*   **具體驗證要求**：必須設計整合測試，監控 `/initialpose` 主題超過定時器週期（例如等待 5 秒以上），確保在系統生命週期內**絕對只有一筆**訊息產出，驗證防呆與狀態持久機制。

## 4. 時間戳繼承與回退邏輯 (Timestamp Fallback Logic)
*   針對 `odom2baselink.py` 的 TF 廣播，必須精確驗證時間戳的處理邏輯。
*   **具體驗證要求**：
    1.  當參數 `use_odom_stamp` 為 `True` 且接收到的 `/odom` 訊息之 `header.stamp.sec` 不為 0 時，發布的 TF `header.stamp` **必須完全等於** 輸入的 Odometry 時間戳。
    2.  當參數 `use_odom_stamp` 為 `False`，或接收到的 `/odom` 訊息時間戳為空 (sec = 0) 時，發布的 TF `header.stamp` **必須被更新為當前系統時間** (`get_clock().now()`)。

## 5. 數學轉換驗證 (Mathematical Transformation)
*   針對 `initial_pose_publisher` 中的 `quaternion_from_yaw` 函式，必須在邏輯測試中給定明確的 `yaw` 邊界參數（例如 $0, \pi, \pi/2$），並精確斷言輸出的 `orientation.z` 與 `orientation.w` 是否符合預期的三角函數計算結果。

## 6. 黑箱行程測試優先
*   本專案之節點屬於單純的資料流轉換，無複雜內部隱藏狀態，因此主要採用基於 Python `launch_testing` 或 `pytest` 的黑箱行程測試，藉由獨立 OS 行程啟動節點並驗證其 Topic I/O 行為。
