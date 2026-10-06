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
