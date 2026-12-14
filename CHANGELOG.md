## Unreleased

- The repository is now licensed under Apache-2.0: a top-level `LICENSE`
  file is added, and `amr_robot_description/package.xml` declares
  `Apache-2.0` instead of `TODO`, matching `amr_bringup` and `amr_nav2`.
  No code or launch behavior changes.

- 本 repo 改以 Apache-2.0 授權：新增根目錄 `LICENSE`，`amr_robot_description/package.xml`
  的授權由 `TODO` 改為 `Apache-2.0`，與 `amr_bringup`、`amr_nav2` 一致。程式與 launch
  行為都沒有改變。

- `amr_bringup` has a new launch argument `upper_module` (default `none`) that
  selects the device stacked on the AMR and launches its nodes: `none` = base
  only, `spray` = spray module (`disinfect_module_control.launch.py`). An
  unknown value stops the bringup with the list of valid names. `amr_bringup`
  now exec-depends on `disinfect_module_control_ros2`.

- `amr_bringup` 新增 launch 參數 `upper_module`（預設 `none`），選擇 AMR 上層疊加的裝置並
  啟動對應的 node：`none` = 只有底盤，`spray` = 噴霧模組（`disinfect_module_control.launch.py`）。
  給了不認得的值，bringup 會停下並列出可用名稱。`amr_bringup` 新增 exec_depend
  `disinfect_module_control_ros2`。

## v2.0.0 — 2026-11-23

| | |
|---|---|
| Upstream project | None — written in-house |
| GitLab group | `robot_configs` |

| Package | Version | Origin |
|---|---|---|
| `amr_bringup` | 2.0.0 | in-house |
| `amr_nav2` | 2.0.0 | in-house |
| `amr_robot_description` | 2.0.0 | in-house |

`v2.0.0` makes the robot bring-up record every task and feed the cameras to
Nav2 by default, fixes the side ultrasound frames and the repo-root lookup,
and strips `amr_nav2` down to the one launch file the robots use. It is MAJOR
because `amr_nav2` no longer installs files that `v1.1.0` shipped, and because
a default start now needs two packages that `v1.1.0` did not.

Changes in this tag:

- **Recorder and camera LaserScan in the bring-up** (`amr_bringup.launch.py`,
  `9bbeb46`). New `enable_recorder` (default `true`) includes
  `recorder/launch/rosbag_recorder.launch.py`, the recorder that
  `disinfect_mgr_ros2` drives over `/recorder` for one bag per task run. New
  `camera_avoidance_laserscan` (default `true`) makes `camera_avoidance` turn
  its filtered clouds into `/front_camera_scan` and `/rear_camera_scan` for
  the Nav2 `camera_layer`. `amr_bringup` now has an `exec_depend` on
  `recorder`.
- **`amr_nav2` installs only `launch/ros2_nogo_nav.launch.py`** (`e1e36a0`).
  Its `config` (`nav2_params_amr100`, `amr500`, `clean`), `maps` and `rviz`
  directories and the four simulation launch files (`nav2_sim`,
  `isaac_nav2_sim`, `navigation_sim`, `sim_amr`) are removed: robots load
  their Nav2 parameters, maps and rviz files from `~/ros2_amr/config`, and the
  simulation launches pointed at those removed files or at `amr_bringup`
  directories that no longer exist.
- **Costmap watchdogs off in simulation** (`ros2_nogo_nav.launch.py`,
  `c1a2057`). Only with `use_sim_time:=true`, `expected_update_rate` is
  rewritten to `0.0`: Isaac's depth clouds arrive at about 1 Hz with gaps over
  2 s on a loaded host and stalled `controller_server` for 1–7 s per goal. The
  robot keeps the watchdog from `nav2_params.yaml`.
- **Side ultrasound frames where the sensors are mounted**
  (`amr_robot_description`, `ab07c60`). On AMR50 and AMR50_beta the side
  sensors sit on the front half of the body (x = +0.13, was −0.13); the left
  one faces left (yaw +π/2, was π). AMR100 keeps them on the rear half. Only
  TF and visualisation use these frames; `velocity_priority` reads the ranges
  directly.
- **Repo-root lookup** (`amr_bringup.launch.py`, `066eff3`). The bring-up
  found the repository root through `service/config`, a layout from before the
  `config` submodule moved to `config/`. Without a leftover `service/config`
  folder the SLAM launch was looked up in the wrong place and the default
  `config_root` did not exist.
- Bring every version to `2.0.0`.

Notes:

- **Breaking for a start that relies on removed files:** anything that
  included `amr_nav2`'s simulation launches or loaded its `config`, `maps` or
  `rviz` files must use `~/ros2_amr/config` instead.
- **New runtime dependencies:** a default start needs `recorder` (the `ros2_amr`
  release candidate pins `v1.0.0`) and, through `camera_avoidance`, `pointcloud_to_laserscan`
  (now `amr_ros2/pointcloud_to_laserscan` `v1.0.0`; until it is a `ros2_amr`
  submodule, a robot needs it installed some other way). Pass
  `enable_recorder:=false` or `camera_avoidance_laserscan:=false` to start
  without them.
- Tested on ROS2 amr005 (`192.168.1.72`) as part of the `ros2_amr` release
  candidate on 2026-11-20: three FMS task runs finished (9/9 goals, 3/3
  docking). Each run recorded its own bag, and both camera scans reached the
  costmaps at about 6 Hz. ROS2_003 (`192.168.1.73`) has run the repo-root fix
  since 2026-11-17.
- `amr_bringup/setup.py` is still unused (see `v1.0.0`); its version is bumped
  with the rest.

`v2.0.0` 讓實車 bringup 預設就會錄下每個任務、把相機資料接進 Nav2，修正側邊超音波的
frame 與 repo 根目錄的判斷，並把 `amr_nav2` 精簡到實車實際使用的那一個 launch 檔。
升主版號有兩個原因：`amr_nav2` 不再安裝 `v1.1.0` 有提供的檔案，而且預設啟動需要兩個
`v1.1.0` 用不到的套件。

本 tag 包含的變更：

- **bringup 加入 recorder 與相機 LaserScan**（`amr_bringup.launch.py`，`9bbeb46`）。
  - 新增 `enable_recorder`（預設 `true`），會 include
    `recorder/launch/rosbag_recorder.launch.py`。`disinfect_mgr_ros2` 透過 `/recorder`
    控制這個 recorder，每趟任務錄一包 bag。
  - 新增 `camera_avoidance_laserscan`（預設 `true`），讓 `camera_avoidance` 把過濾後的
    點雲轉成 `/front_camera_scan`、`/rear_camera_scan`，給 Nav2 的 `camera_layer` 用。
  - `amr_bringup` 新增 `recorder` 的 `exec_depend`。
- **`amr_nav2` 只安裝 `launch/ros2_nogo_nav.launch.py`**（`e1e36a0`）。
  - 移除的檔案：
    - `config` 目錄（`nav2_params_amr100`、`amr500`、`clean`）；
    - `maps`、`rviz` 兩個目錄；
    - 四個模擬用 launch（`nav2_sim`、`isaac_nav2_sim`、`navigation_sim`、`sim_amr`）。
  - 實車的 Nav2 參數、地圖與 rviz 檔都從 `~/ros2_amr/config` 讀取；這些模擬 launch 指向
    的是被移除的檔案，或 `amr_bringup` 裡早已不存在的目錄。
- **模擬時關閉 costmap watchdog**（`ros2_nogo_nav.launch.py`，`c1a2057`）。
  - 只有 `use_sim_time:=true` 時，才會把 `expected_update_rate` 改寫成 `0.0`。
  - 原因：主機負載高時，Isaac 的深度點雲大約 1 Hz、間隔超過 2 s，會讓
    `controller_server` 每個目標卡住 1–7 s。
  - 實車照用 `nav2_params.yaml` 的設定。
- **側邊超音波 frame 改到實際安裝位置**（`amr_robot_description`，`ab07c60`）。
  - AMR50 與 AMR50_beta 的側邊感測器在車身前半部：x = +0.13，原本寫 −0.13。
  - 左側那顆朝左：yaw +π/2，原本寫 π。
  - AMR100 照舊在後半部。
  - 只有 TF 與顯示會用到這些 frame，`velocity_priority` 直接讀距離值，不受影響。
- **repo 根目錄判斷**（`amr_bringup.launch.py`，`066eff3`）。
  - bringup 原本透過 `service/config` 找 repo 根目錄，這是 `config` 子模組移到 `config/`
    之前的目錄結構。
  - 沒有殘留的 `service/config` 時，會到錯的地方找 SLAM 的 launch 檔，預設的
    `config_root` 也不存在。
- 所有版號統一為 `2.0.0`。

注意事項：

- **依賴已移除檔案的啟動方式會壞掉：** 有 include `amr_nav2` 的模擬 launch，或讀取它的
  `config`、`maps`、`rviz` 檔的，都要改用 `~/ros2_amr/config`。
- **新的執行期依賴：** 預設啟動需要兩個套件：
  - `recorder`（`ros2_amr` 候選版 pin 的是 `v1.0.0`）；
  - 透過 `camera_avoidance` 需要 `pointcloud_to_laserscan`。它現在是
    `amr_ros2/pointcloud_to_laserscan` `v1.0.0`；在它成為 `ros2_amr` 子模組之前，車上要用
    其他方式安裝。

  不需要這兩個功能時，可以加 `enable_recorder:=false` 或 `camera_avoidance_laserscan:=false`。
- **測試：** 2026-11-20 隨 `ros2_amr` 候選版在 ROS2 amr005（`192.168.1.72`）實車測試：
  - FMS 任務 3 趟都完成（導航 9/9、充電對位 3/3）；
  - 每趟各自錄成一包 bag；
  - 前後相機 scan 約 6 Hz 進入 costmap。

  ROS2_003（`192.168.1.73`）從 2026-11-17 起就在用 repo 根目錄的修正。
- `amr_bringup/setup.py` 仍未被使用（見 `v1.0.0`），版號一併更新。

## v1.1.0 — 2026-10-08

| | |
|---|---|
| Upstream project | None — written in-house |
| GitLab group | `robot_configs` |

| Package | Version | Origin |
|---|---|---|
| `amr_bringup` | 1.1.0 | in-house |
| `amr_nav2` | 1.1.0 | in-house |
| `amr_robot_description` | 1.1.0 | in-house |

`v1.1.0` lets one branch serve both the robot and Isaac Sim, replacing the
separate `sim` branch that had the drivers commented out. `use_sim_time:=true`
now also means "no physical hardware" (Isaac Sim, or bag replay, which needs no
drivers either). The robot path (`use_sim_time:=false`, the default) is
unchanged.

Changes in this tag (all in `amr_bringup.launch.py`):

- **Drivers only on the robot.** The sllidar and RealSense drivers start only
  when `use_sim_time` is `false`. In simulation Isaac Sim publishes the same
  scan and camera topics and frames.
- **AprilTag in both modes.** `dock_ros2` relies on its `dock_bundle` TF, so
  detection keeps running in simulation and docking can be tested there.
- **No ultrasound gating in simulation.** `/ultrasound_1..8` never publish in
  simulation and `velocity_priority` would otherwise zero every `/cmd_vel`.
- **Simulation SLAM overlay.** In simulation, `config_root/sim/slam_params.yaml`
  (if present) is layered on top of `slam_params.yaml` for the lifecycle SLAM
  node.
- **rosbridge on the simulation clock.** The rosbridge include was the only one
  in the file with no launch arguments, so the bridge and rosapi ran on the
  wall clock while every other node followed `/clock`. `use_sim_time` is now
  passed through, the way the `system_control` includes beside it already do.
- Bring every version to `1.1.0`.

Notes:

- Passing `use_sim_time` to rosbridge needs `rosbridge_suite_ros2` `v1.1.0`,
  which declares that argument. The simulation overlay comes from config
  `v1.1.0`.
- `amr_bringup/setup.py` is still unused (see `v1.0.0`); its version is bumped
  with the rest.

`v1.1.0` 讓同一條分支同時服務實機與 Isaac Sim，取代原本把驅動註解掉的獨立 `sim`
分支。`use_sim_time:=true` 現在同時代表「沒有實體硬體」（Isaac Sim，或同樣不需要
驅動的 bag 重播）。實機路徑（`use_sim_time:=false`，預設值）行為不變。

本 tag 包含的變更（皆在 `amr_bringup.launch.py`）：

- **驅動只在實機啟動。** sllidar 與 RealSense 驅動只在 `use_sim_time` 為 `false`
  時啟動。模擬時由 Isaac Sim 發布相同的 scan、相機 topic 與 frame。
- **兩種模式都啟動 AprilTag。** `dock_ros2` 依賴其 `dock_bundle` TF，因此模擬時
  照常偵測，充電對位也能在模擬中測試。
- **模擬時關閉超音波閘控。** 模擬中 `/ultrasound_1..8` 不會發布，否則
  `velocity_priority` 會把所有 `/cmd_vel` 歸零。
- **模擬用 SLAM 參數覆蓋。** 模擬時若存在 `config_root/sim/slam_params.yaml`，
  會疊加在 lifecycle SLAM 節點的 `slam_params.yaml` 之上。
- **rosbridge 跟隨模擬時鐘。** 原本 rosbridge 的 include 是檔案中唯一沒帶 launch
  參數的，因此 bridge 與 rosapi 使用牆鐘，其餘節點則跟隨 `/clock`。現在比照旁邊
  `system_control` 的 include，把 `use_sim_time` 傳下去。
- 所有版號統一為 `1.1.0`。

注意事項：

- 傳 `use_sim_time` 給 rosbridge 需要已宣告該參數的 `rosbridge_suite_ros2`
  `v1.1.0`。模擬用 SLAM 參數來自 config `v1.1.0`。
- `amr_bringup/setup.py` 仍未被使用（見 `v1.0.0`），版號一併更新。

## v1.0.0 — 2026-10-06

| | |
|---|---|
| Upstream project | None — written in-house |
| GitLab group | `robot_configs` |
| First commit | 2026-01 (repository imported) |

| Package | Version | Origin |
|---|---|---|
| `amr_bringup` | 1.0.0 | in-house (0.0.0 → 1.0.0) |
| `amr_nav2` | 1.0.0 | in-house (0.0.0 → 1.0.0) |
| `amr_robot_description` | 1.0.0 | in-house (0.0.1 → 1.0.0) |

This repository contains no open-source upstream code. All three packages were
written in-house. It is the robot's top-level configuration: what to launch,
with which parameters, and what the robot looks like.

`v1.0.0` is the first tag cut on this repository. It declares the bring-up
production-ready, and carries one build fix that had to land first.

What the packages do:

- `amr_bringup` — the top-level bring-up. `amr_bringup.launch.py` starts the
  whole stack: robot description, lidars, cameras, AprilTag, micro-ROS CCU,
  nav2, SLAM, rosbridge, system control, docking and the AMR tools, with the
  map saver and lifecycle managers alongside. `startup_ccu.launch.py` brings
  up the lower-computer link on its own.
- `amr_nav2` — the nav2 parameter sets per robot model
  (`nav2_params_amr100`, `amr500`, `clean`), the maps, the RViz layouts and
  the simulation launches.
- `amr_robot_description` — the URDF, meshes and joint configuration for the
  AMR, plus the robot state and display launches.

Changes in this tag:

- **Fix the build.** `amr_bringup/CMakeLists.txt` installed `config`,
  `launch`, `maps`, `rviz` and `worlds`, but `b1b68df` deleted every one of
  those except `launch` without touching the CMakeLists. CMake's
  `install(DIRECTORY)` aborts on a missing source directory, so
  `colcon build` of `amr_bringup` had been failing at the install step. It now
  installs only `launch`.
- Add the `camera_avoidance` feature to the bring-up launch.
- Add `turn_signal` and drop the `teleop_joy` launch from `amr_bringup`, then
  fix its launch parameter format.
- Remove the unused `config`, `maps`, `worlds` and `rviz` folders.
- Set the lidar inverse configuration.
- Launch `system_control` and `api_control`.
- Move `amr_pose` out into its own repository.
- Move the workspace path from `ros2_amr50` to `ros2_amr`.
- Bring every version to `1.0.0`.

Notes:

- `amr_bringup/setup.py` is **not used**. All three packages are
  `ament_cmake`, and `amr_bringup` has no Python module directory, so the
  `entry_points` in that file point at a module that does not exist. Its
  version is bumped with the rest so no stale number is left behind, but the
  file itself is dead weight and could be deleted.
- This release also carries the four commits that were sitting on `dev`
  (`b1b68df`, `859f763`, `02baa98`, `8655a1f`, all by Andy_Chi) and had not
  yet reached `main`.
- The `sim` and `add_test` branches are **not** included in this release.

本 repo 不含任何開源上游程式碼，三個套件皆為自行開發。它是車輛最上層的設定：要啟動
什麼、用什麼參數、車子長什麼樣子。

`v1.0.0` 是本 repo 第一個 tag，宣告 bring-up 進入正式可用狀態，並包含一筆必須先
處理的編譯修正。

各套件的功能：

- `amr_bringup` — 最上層的啟動。`amr_bringup.launch.py` 啟動整個 stack：機器人
  描述、光達、相機、AprilTag、micro-ROS CCU、nav2、SLAM、rosbridge、系統控制、
  充電對位與 AMR 工具，並一併帶起 map saver 與各 lifecycle manager。
  `startup_ccu.launch.py` 則單獨啟動下位機連線。
- `amr_nav2` — 各車型的 nav2 參數集（`nav2_params_amr100`、`amr500`、`clean`）、
  地圖、RViz 版面與模擬啟動檔。
- `amr_robot_description` — AMR 的 URDF、網格模型與關節設定，以及 robot state
  與 display 的啟動檔。

本 tag 包含的變更：

- **修正編譯失敗。** `amr_bringup/CMakeLists.txt` 原本要安裝 `config`、`launch`、
  `maps`、`rviz`、`worlds`，但 `b1b68df` 把除了 `launch` 以外全部刪除，卻沒有改
  CMakeLists。CMake 的 `install(DIRECTORY)` 遇到不存在的來源目錄會直接中止，因此
  `amr_bringup` 的 `colcon build` 一直在 install 階段失敗。現在只安裝 `launch`。
- 將 `camera_avoidance` 功能加入 bring-up 啟動流程。
- 加入 `turn_signal`，並自 `amr_bringup` 移除 `teleop_joy` 啟動檔，之後修正其
  launch 參數格式。
- 移除不再使用的 `config`、`maps`、`worlds`、`rviz` 資料夾。
- 設定光達的反向配置。
- 啟動 `system_control` 與 `api_control`。
- 將 `amr_pose` 拆分到獨立的 repo。
- 工作區路徑由 `ros2_amr50` 改為 `ros2_amr`。
- 所有版號統一為 `1.0.0`。

注意事項：

- `amr_bringup/setup.py` **並未被使用**。三個套件都是 `ament_cmake`，而
  `amr_bringup` 沒有 Python 模組目錄，該檔案裡的 `entry_points` 指向一個不存在的
  模組。版號還是一起更新，避免留下過時的數字，但這個檔案本身是冗餘的，可以刪除。
- 本次發佈同時帶入原本停在 `dev`、尚未進入 `main` 的四筆 commit（`b1b68df`、
  `859f763`、`02baa98`、`8655a1f`，皆為 Andy_Chi 所提交）。
- `sim` 與 `add_test` 分支**不**包含在本次發佈內。
