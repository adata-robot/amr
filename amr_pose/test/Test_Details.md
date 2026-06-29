# Test: AMR Pose 完整測試規格與架構報告

本文件詳盡記錄 `amr_pose` 專案中所有的測試案例。本報告以**「最高完整度」**為原則，為開發與測試人員提供極度透明的資訊，涵蓋測試架構、邏輯說明，以及**每一項獨立測項的精確輸入輸出 (I/O) 對應表**。

本文件各項測試嚴格依照 `amr_pose.md` (Handbook) 的內容建立具體測項，以確保功能實現與規格說明完全對齊。

---

## 目錄 (Table of Contents)
- [測試內容](#測試內容)
  - [1. 組件測試 (Component Tests)](#1-組件測試-component-tests)
    - [1.1 初始姿態發布邏輯驗證 (`initial_pose_publisher`)](#11-初始姿態發布邏輯驗證-initial_pose_publisher)
      - [1.1.1 參數讀取與數學轉換驗證](#111-參數讀取與數學轉換驗證)
        - [1.1.1.1 預設參數發布驗證](#1111-預設參數發布驗證)
        - [1.1.1.2 邊界 Yaw 角轉換驗證 (Pi)](#1112-邊界-yaw-角轉換驗證-pi)
      - [1.1.2 節點發現與重試機制驗證 (Discovery & Multi-shot)](#112-節點發現與重試機制驗證-discovery--multi-shot)
        - [1.1.2.1 節點未就緒之攔截驗證 (Negative Discovery)](#1121-節點未就緒之攔截驗證-negative-discovery)
        - [1.1.2.2 節點就緒觸發與 3 次重試驗證 (Positive Discovery & Multi-shot)](#1122-節點就緒觸發與-3-次重試驗證-positive-discovery--multi-shot)
    - [1.2 里程計轉 TF 邏輯驗證 (`odom2baselink`)](#12-里程計轉-tf-邏輯驗證-odom2baselink)
      - [1.2.1 基礎對應與座標轉換驗證](#121-基礎對應與座標轉換驗證)
        - [1.2.1.1 預設參數與 TF 結構驗證](#1211-預設參數與-tf-結構驗證)
        - [1.2.1.2 正常 Odometry 對應 TF 驗證](#1212-正常-odometry-對應-tf-驗證)
        - [1.2.1.3 自定義 Frame ID 參數驗證](#1213-自定義-frame-id-參數驗證)
      - [1.2.2 時間戳策略切換驗證](#122-時間戳策略切換驗證)
        - [1.2.2.1 Odom 時間戳繼承驗證 (use_odom_stamp=True)](#1221-odom-時間戳繼承驗證-use_odom_stamptrue)
        - [1.2.2.2 Odom 時間為零之回退驗證 (use_odom_stamp=True)](#1222-odom-時間為零之回退驗證-use_odom_stamptrue)
        - [1.2.2.3 強制系統時間策略驗證 (use_odom_stamp=False)](#1223-強制系統時間策略驗證-use_odom_stampfalse)
    - [1.3 異常漏洞測試 (Robustness Tests)](#13-異常漏洞測試-robustness-tests)
      - [1.3.1 里程計資料防護驗證 (`odom2baselink`)](#131-里程計資料防護驗證-odom2baselink)
        - [1.3.1.1 非法四元數防禦驗證 (All Zero Quaternion)](#1311-非法四元數防禦驗證-all-zero-quaternion)
        - [1.3.1.2 無效座標值注入驗證 (NaN Position)](#1312-無效座標值注入驗證-nan-position)
        - [1.3.1.3 無效座標值注入驗證 (INF Position)](#1313-無效座標值注入驗證-inf-position)
        - [1.3.1.4 協方差爆炸攔截驗證 (Covariance Explosion)](#1314-協方差爆炸攔截驗證-covariance-explosion)
        - [1.3.1.5 空 Frame ID 攔截驗證 (Both Parent and Child Empty)](#1315-空-frame-id-攔截驗證-both-parent-and-child-empty)
        - [1.3.1.6 空父 Frame ID 攔截驗證 (Empty Parent Frame ID)](#1316-空父-frame-id-攔截驗證-empty-parent-frame-id)
        - [1.3.1.7 空子 Frame ID 攔截驗證 (Empty Child Frame ID)](#1317-空子-frame-id-攔截驗證-empty-child-frame-id)
- [測試報告](#測試報告)
  - [1. 測試結果](#1-測試結果)
  - [2. 測試日誌](#2-測試日誌)
  - [3. 測試覆蓋率報告](#3-測試覆蓋率報告)
  - [4. 測試結果分析](#4-測試結果分析)

---

## 測試內容

## 1. 組件測試 (Component Tests)

組件測試位於 `test/component/`，採用 **黑箱行程測試 (Black-Box Process Testing)**。測試程式透過 `launch_testing` 在獨立行程中拉起待測節點，模擬真實環境下的參數注入與 Topic 通訊。

### 1.0 組件測試架構圖

**架構 A：初始姿態發布測試 (`initial_pose_publisher`)**
```text
+-------------------------------------------------------------+
|                   Python pytest Client                      |
|            (啟動節點，並監聽 /initialpose 進行驗證)             |
+-------------------------------^-----------------------------+
                                |
                                | 2. Subscribe & Verify Exactly 3 messages
                                |
+-------------------------------+-----------------------------+
|                     initial_pose_publisher                  |
|                         （待測單元, DUT）                     |
|                                                             |
|                            [Logic]                          |
| Param Load -> 1s Polling Timer ->  Wait /amcl -> Publish 3x |
+-------------------------------+-----------------------------+
                                ^
                                | 1. Launch with Params
                                |    (x, y, yaw)
                   (Launch Argument Injection)
```

**架構 B：里程計轉 TF 測試 (`odom2baselink`)**
```text
+-----------------------------------------------------------------+
|                     Python pytest Client                        |
|              (模擬 Odometry 發布，並攔截 TF 進行驗證)               |
+-----------+-----------------------^-----------------------------+
            |                       |
            | 1. Publish Mock       | 2. Listen & Verify
            |    Odometry (QoS: 50) |    (TF Transformations)
            v                       |
    /odom (nav_msgs/msg/Odometry)   | /tf (tf2_msgs/msg/TFMessage)
            |                       |
            v                       |
+-----------+-----------------------+-----------------------------+
|                         odom2baselink                           |
|                        （待測單元, DUT）                          |
|                                                                 |
|  [Logic]: Odom Callback -> Timestamp Check -> TF Broadcaster    |
+-----------------------------------+-----------------------------+
                                    ^
                                    | 0. Launch with Params
                                    |    (frame_id, use_odom_stamp)
                       (Launch Argument Injection)
```

---

### 1.1 初始姿態發布邏輯驗證 (`initial_pose_publisher`)
*   **測試目標**：驗證節點在不同參數下的發布行為與數學轉換精確度，並透過檔案隔離解決 Single-shot 狀態鎖死問題。

### 1.1.1 參數讀取與數學轉換驗證

### 1.1.1.1 預設參數發布驗證
*   **測試檔名稱**：`test_initial_pose_default.py`
*   **測項名稱**：`test_default_pose_publishing`
*   **測項說明**：驗證節點在不給予任何參數時，是否正確發布 Handbook 定義的預設初始位姿。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **環境啟動** | 啟動節點，不帶任何參數。同時啟動 `amcl` 模擬節點。 | 節點成功啟動並讀取預設值。 | - |
| **資料監聽** | 監聽 `/initialpose` 訊息。<br>QoS: 10, Timeout: 10.0s | 收到訊息且內容如下：<br>`pos`:{x:0.0, y:0.0, z:0.0}<br>`quat`:{x:0.0, y:0.0, z:0.0, w:1.0}<br>**Cov`:[0]:0.25, [7]:0.25, [35]:0.0685** | **【全成員遍歷】**：驗證 Position, Orientation 與 Covariance 的每一項成員是否完全精確。 <br>Error: `Specific field mismatch. Expected {exp}, Actual {act}`. |

### 1.1.1.2 邊界 Yaw 角轉換驗證 (Pi)
*   **測試檔名稱**：`test_initial_pose_custom_yaw.py`
*   **測項名稱**：`test_yaw_to_quaternion_conversion`
*   **測項說明**：驗證當 Yaw 角為 $\pi$ (180度)時，內部的自定義四元數轉換邏輯是否精確。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **參數注入** | `x`:=1.5, `y`:=2.0, `yaw`:=3.1415926535<br>啟動 `amcl` 模擬節點。 | 參數成功覆寫 | - |
| **資料驗證** | 攔截 `/initialpose` 訊息 | 收到訊息且內容如下：<br>`pos`:{x:1.5, y:2.0, z:0.0}<br>`quat`:{x:0.0, y:0.0, z:1.0, w:0.0}<br>**Cov`:[0]:0.25, [7]:0.25, [35]:0.0685** | **【數學精確度】**：驗證三角函數轉換 $\sin(\pi/2)$ 與 $\cos(\pi/2)$ 的邊界精度，並執行全欄位斷言。 <br>Error: `Quaternion components mismatch at Pi`. |

### 1.1.2 節點發現與重試機制驗證 (Discovery & Multi-shot)

### 1.1.2.1 節點未就緒之攔截驗證 (Negative Discovery)
*   **測試檔名稱**：`test_initial_pose_negative_discovery.py`
*   **測項名稱**：`test_no_publish_before_amcl`
*   **測項說明**：驗證在 `/amcl` 節點出現前，`initial_pose_publisher` 應持續等待且不發布任何訊息。模擬 /amcl 消失 的情境。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **負向監控** | 啟動節點後，在不啟動 `/amcl` 的情況下，監聽 `/initialpose` 長達 5.0 秒。 | 接收到的訊息總數 **必須等於 0**。 | 驗證節點發現機制的攔截能力。 <br>Error: `Node published initial pose before /amcl was ready`. |

### 1.1.2.2 節點就緒觸發與 3 次重試驗證 (Positive Discovery & Multi-shot)
*   **測試檔名稱**：`test_initial_pose_multi_shot.py`
*   **測項名稱**：`test_publish_exactly_three_times`
*   **測項說明**：驗證當 `/amcl` 出現後，節點開始發布並在發布 3 次後停止。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **節點觸發** | 啟動一個名為 `amcl` 的虛擬節點。 | `initial_pose_publisher` 偵測到節點。 | - |
| **次數斷言** | 持續監聽 `/initialpose` 直到訊息停止（或超時）。 | 接收到的訊息總數 **剛好等於 3**。 | **【狀態一致性】**：驗證 Multi-shot 計數器，且**循環比對這 3 筆訊息內容是否高度一致**。 <br>Error: `Multi-shot count mismatch or content jitter detected`. |

---

### 1.2 里程計轉 TF 邏輯驗證 (`odom2baselink`)
*   **測試檔名稱**：`test_odom2baselink_logic.py`
*   **測試目標**：驗證 Odometry 到 TF 的對應關係、Frame ID 切換以及時間戳策略。本測試採用 Discovery 等待機制與 Frame ID 過濾，確保高度穩定性。

### 1.2.1 基礎對應與座標轉換驗證

### 1.2.1.1 預設參數與 TF 結構驗證
*   **測項名稱**：`test_odom_tf_default_parameters`
*   **測項說明**：驗證節點在不給予任何參數時，是否能正確使用預設 Frame ID ("odom" -> "base_link")。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **環境啟動** | 啟動節點，不帶任何參數。 | 節點成功啟動並讀取預設值。 | - |
| **資料模擬** | 發布一筆 `/odom` 訊息。 | 節點 Callback 觸發。 | - |
| **TF 監聽** | 攔截 `/tf` 訊息。 | `header.frame_id` = "odom"<br>`child_frame_id` = "base_link" | 驗證預設參數綁定。 <br>Error: `Default Frame ID mismatch`. |

### 1.2.1.2 正常 Odometry 對應 TF 驗證
*   **測項名稱**：`test_odom_to_tf_translation`
*   **測項說明**：驗證輸入的里程計座標與姿態能 1:1 被映射到 TF Tree 中。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **輸入模擬** | 發布 `/odom` (QoS: 50)：<br>`pos`: {x: 5.5, y: 1.2, z: 0.0}<br>`quat`: {x: 0.0, y: 0.0, z: 0.707, w: 0.707} | 節點 Callback 被觸發 | - |
| **TF 監聽** | 訂閱 `/tf` 主題並過濾對應之 `frame_id` | `trans`: {x: 5.5, y: 1.2, z: 0.0}<br>`rot`: {x: 0.0, y: 0.0, z: 0.707, w: 0.707} | **【全空間遍歷】**：攔截 TF 變換後，針對 $x, y, z$ 位移與 $x, y, z, w$ 旋轉執行窮舉斷言。 <br>Error: `TF exhaustive field mismatch. Expected: {exp}, Actual: {act}`. |

### 1.2.1.3 自定義 Frame ID 參數驗證
*   **測項名稱**：`test_custom_frame_id_parameters`
*   **測項說明**：驗證透過參數修改 Frame ID 後，TF 訊息中的 frame 欄位能同步更新。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **配置參數** | `frame_id`: "map_test"<br>`child_frame_id`: "base_test" | 參數成功加載 | - |
| **輸出檢查** | 攔截 `/tf` 訊息 | `header.frame_id` = "map_test"<br>`child_frame_id` = "base_test" | 驗證參數控制 TF 結構。 <br>Error: `Custom Frame ID not applied`. |

### 1.2.2 時間戳策略切換驗證

### 1.2.2.1 Odom 時間戳繼承驗證 (use_odom_stamp=True)
*   **測項名稱**：`test_use_odom_stamp_true_with_valid_stamp`
*   **測項說明**：驗證在預設情況下，TF 訊息的時間戳必須與輸入的 Odometry 完全一致。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **輸入模擬** | 發布 `/odom`，時間戳 `stamp.sec`: 1680000000 | - | - |
| **輸出檢查** | 讀取 TF 訊息之 `header.stamp.sec` | 數值 **必須等於** 1680000000 | 驗證時間戳繼承。 <br>Error: `TF did not inherit Odom timestamp`. |

### 1.2.2.2 Odom 時間為零之回退驗證 (use_odom_stamp=True)
*   **測項名稱**：`test_use_odom_stamp_true_with_zero_stamp`
*   **測項說明**：驗證當輸入的時間戳無效 (sec=0) 時，系統能自動切換為當前系統時間，避免發布無效 TF。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **輸入模擬** | 發布 `/odom`，時間戳 `stamp.sec`: 0 | - | - |
| **輸出檢查** | 讀取 TF 訊息之 `header.stamp.sec` | 數值 **必須大於** 0 (接近目前時間) | 驗證 Fallback 邏輯。 <br>Error: `TF published with zero timestamp`. |

### 1.2.2.3 強制系統時間策略驗證 (use_odom_stamp=False)
*   **測項名稱**：`test_use_odom_stamp_false`
*   **測項說明**：驗證當關閉繼承功能時，系統必須忽略輸入時間並強行使用最新系統時間。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **參數配置** | `use_odom_stamp`: False | 參數加載 | - |
| **輸入模擬** | 發布 `/odom`，`stamp.sec`: 99999 | - | - |
| **輸出檢查** | 讀取 TF 訊息之 `header.stamp.sec` | 數值 **不得等於** 99999 | 驗證策略強制性. <br>Error: `TF incorrectly used Odom time when disabled`. |

---

### 1.3 異常漏洞測試 (Robustness Tests)

本章節專注於輸入極端或非法資料，驗證系統的防禦與容錯能力。透過這些測試向開發者提出邊界防護的改善建議。

### 1.3.1 里程計資料防護驗證 (`odom2baselink`)
*   **測試檔名稱**：`test_odom2baselink_robustness.py`
*   **測試目標**：驗證節點在面對底層硬體異常（如不合法的姿態資料）時，是否具備第一線攔截能力，避免毒藥資料污染整個 TF Tree。

### 1.3.1.1 非法四元數防禦驗證 (All Zero Quaternion)
*   **測項名稱**：`test_invalid_quaternion_protection`
*   **測項說明**：當輸入的四元數長度為 0 (`x=0, y=0, z=0, w=0`) 時（數學上為非法），節點應拒絕廣播此 TF。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **異常注入** | 發布一筆非法的 `/odom`：<br>`quat`: {x: 0.0, y: 0.0, z: 0.0, w: 0.0} | 節點收到非法訊息 | - |
| **防禦驗證** | 攔截 `/tf` 訊息 | **未收到**對應的 TF 廣播。 | 驗證節點具備資料防護能力，不會盲目轉發無任何朝向之四元數。 <br>Error: `Node dangerously broadcasted an invalid all-zero quaternion`. |

### 1.3.1.2 無效座標值注入驗證 (NaN Position)
*   **測項名稱**：`test_nan_position_protection`
*   **測項說明**：當輸入的里程計座標包含 `NaN` (Not a Number) 時，節點必須攔截資料，避免導致整個 TF Tree 運算崩潰。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **數學攻擊** | 發布 `/odom`：<br>`pos.x` = `float('nan')` | 節點收到含 NaN 的訊息 | - |
| **防禦驗證** | 攔截 `/tf` 訊息 | **未收到**對應的 TF 廣播。 | **【開發建議】**：應在 callback 中使用 `math.isnan()` 檢查座標。 <br>Error: `Node failed to intercept NaN position, risking TF Tree collapse`. |

### 1.3.1.3 無效座標值注入驗證 (INF Position)
*   **測項名稱**：`test_inf_position_protection`
*   **測項說明**：當輸入的里程計座標包含 `INF` (Infinity) 時，節點必須攔截資料。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **數學攻擊** | 發布 `/odom`：<br>`pos.y` = `float('inf')` | 節點收到含 INF 的訊息 | - |
| **防禦驗證** | 攔截 `/tf` 訊息 | **未收到**對應的 TF 廣播。 | **【開發建議】**：應在 callback 中使用 `math.isinf()` 檢查座標。 <br>Error: `Node failed to intercept INF position, risking TF Tree collapse`. |

### 1.3.1.4 協方差爆炸攔截驗證 (Covariance Explosion)
*   **測項名稱**：`test_covariance_explosion_protection`
*   **測項說明**：當底層里程計不確定性極大（協方差數值異常高）時，節點應具備過濾機制，避免誤導導航系統。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **信心攻擊** | 發布 `/odom`：<br>`covariance[0]` = 1000.0 | 節點收到極低信心的定位 | - |
| **防禦驗證** | 攔截 `/tf` 訊息 | **未收到**對應的 TF 廣播。 | 防範其單純的將TF資料送上去，造成定位誤差越來越大 <br>Error: `Node broadcasted highly uncertain data as a rigid transform`. |

### 1.3.1.5 空 Frame ID 攔截驗證 (Both Parent and Child Empty)
*   **測項名稱**：`test_empty_frame_id_protection`
*   **測項說明**：當輸入的里程計訊息中 parent 和 child frame ID 皆為空字串時，節點應拒絕發布 TF。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **格式攻擊** | 發布 `/odom`：<br>`header.frame_id` = ""<br>`child_frame_id` = "" | 節點收到含空 ID 的訊息 | - |
| **防禦驗證** | 攔截 `/tf` 訊息 | **未收到**對應的 TF 廣播。 | 驗證節點不會發布無效的 TF 連結。 <br>Error: `Node accepted empty frame_ids and broadcasted a TF anyway`. |

### 1.3.1.6 空父 Frame ID 攔截驗證 (Empty Parent Frame ID)
*   **測項名稱**：`test_empty_parent_frame_id_protection`
*   **測項說明**：當輸入的里程計訊息中只有 parent frame ID 為空時，節點應拒絕發布。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **格式攻擊** | 發布 `/odom`：<br>`header.frame_id` = ""<br>`child_frame_id` = "base_link" | 節點收到非法訊息 | - |
| **防禦驗證** | 攔截 `/tf` 訊息 | **未收到**對應的 TF 廣播。 | 驗證父框架安全性。 <br>Error: `Node accepted an empty parent frame_id`. |

### 1.3.1.7 空子 Frame ID 攔截驗證 (Empty Child Frame ID)
*   **測項名稱**：`test_empty_child_frame_id_protection`
*   **測項說明**：當輸入的里程計訊息中只有 child frame ID 為空時，節點應拒絕發布。

| 測試階段 | 具體動作 / 輸入資料 (I/O) | 預期結果 / 斷言 (Assertions) | 驗證重點 / 失敗訊息 |
| :--- | :--- | :--- | :--- |
| **格式攻擊** | 發布 `/odom`：<br>`header.frame_id` = "odom"<br>`child_frame_id` = "" | 節點收到非法訊息 | - |
| **防禦驗證** | 攔截 `/tf` 訊息 | **未收到**對應的 TF 廣播。 | 驗證子框架安全性。 <br>Error: `Node accepted an empty child frame_id`. |

---

## 測試報告

## 1. 測試結果
- [Azure DevOps 測試結果報告](https://dev.azure.com/AI-BU/ROBOTICS/_testManagement/runs?runId=274&_a=runSummary)

## 2. 測試日誌
- [stdout_stderr.log](report/Test_Result/Failed_Test_Logs/amr_pose/stdout_stderr.log)

## 3. 測試覆蓋率報告
- **摘要報告**: [Summary.md](report/Test_Result/Coverage_Reports/report_out/Summary.md)
- **現狀說明**：由於本套件屬 Python 薄層封裝 (Thin Wrapper) 性質，且受限於 ROS 2 子行程隔離技術限制，源碼覆蓋率顯示為 0%。

## 4. 測試結果分析
- [Test_Report_Analysis.md](report/Test_Report_Analysis.md)
