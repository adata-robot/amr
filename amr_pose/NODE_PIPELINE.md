# amr_pose Node Pipeline

This package provides the pose helper nodes used during AMR bringup. It connects odometry to TF and publishes the robot's initial pose to Nav2/AMCL after odometry starts or restarts.

## Launch Entry

Main launch file:

```bash
ros2 launch amr_pose amr_pose.launch.py
```

The full robot bringup includes this launch file from `amr_bringup` after a 10 second delay:

```bash
ros2 launch amr_bringup amr_bringup.launch.py
```

## Runtime Graph

```text
              /odom
                |
                v
        +----------------+
        | odom2baselink  |
        +----------------+
                |
                v
       TF: odom -> base_link
                |
                v
 +----------------------------+
 | initial_pose_publisher     |
 | waits for odom, map, AMCL  |
 | active + optional TF       |
 +----------------------------+
                |
                v
          /initialpose
                |
                v
          Nav2 / AMCL
```

## Nodes

### `odom2baselink`

Executable:

```bash
ros2 run amr_pose odom2baselink
```

Role:

- Subscribes to `/odom`.
- Broadcasts TF from `odom` to `base_link`.
- Publishes a zero transform at 20 Hz until the first odometry message arrives.
- After odometry starts, uses the odometry pose as the active TF source.

Topics and TF:

| Direction | Name | Type |
| --- | --- | --- |
| Subscribe | `/odom` | `nav_msgs/msg/Odometry` |
| Broadcast | `odom -> base_link` | `tf2` transform |

Parameters:

| Parameter | Default | Description |
| --- | --- | --- |
| `frame_id` | `odom` | Parent TF frame. |
| `child_frame_id` | `base_link` | Child TF frame. |
| `use_odom_stamp` | `true` | Use odometry message timestamp when it is valid. |

### `initial_pose_publisher`

Executable:

```bash
ros2 run amr_pose initial_pose_publisher
```

Role:

- Subscribes to the configured odometry topic, default `/odom`.
- Detects when odometry timestamps begin changing.
- Optionally waits for a map message, default `/map`.
- Optionally waits for AMCL lifecycle state `active`, default `/amcl/get_state`.
- Optionally waits for `odom -> base_link` TF before publishing.
- Publishes the configured pose to `/initialpose` three times.
- Stops publishing when odometry stops, then waits for the next odometry restart.

Topics:

| Direction | Name | Type |
| --- | --- | --- |
| Subscribe | `/odom` | `nav_msgs/msg/Odometry` |
| Subscribe | `/map` | `nav_msgs/msg/OccupancyGrid` |
| Publish | `/initialpose` | `geometry_msgs/msg/PoseWithCovarianceStamped` |
| Listen | `odom -> base_link` | `tf2` transform |
| Client | `/amcl/get_state` | `lifecycle_msgs/srv/GetState` |

Parameters:

| Parameter | Default | Description |
| --- | --- | --- |
| `x` | `0.0` | Initial pose x position in `map`. |
| `y` | `0.0` | Initial pose y position in `map`. |
| `yaw` | `0.0` | Initial pose yaw in radians. |
| `wait_for_tf` | `true` | Wait for TF before publishing initial pose. |
| `tf_parent_frame` | `odom` | Parent frame checked before publishing. |
| `tf_child_frame` | `base_link` | Child frame checked before publishing. |
| `tf_wait_timeout` | `3.0` | Seconds to wait for TF. Negative value waits forever. |
| `odom_topic` | `/odom` | Odometry topic used to detect startup or restart. |
| `odom_timeout` | `1.0` | Seconds without odom timestamp changes before odom is considered stopped. |
| `wait_for_map` | `true` | Wait for a map message before publishing initial pose. |
| `map_topic` | `/map` | Map topic used to confirm localization input is available. |
| `wait_for_amcl_active` | `true` | Wait for AMCL lifecycle state to become active. |
| `amcl_state_service` | `/amcl/get_state` | AMCL lifecycle state service. |

## Startup Sequence

1. `odom2baselink` starts and immediately broadcasts a zero `odom -> base_link` transform.
2. The odometry source begins publishing valid non-zero timestamps on `/odom`.
3. `odom2baselink` switches from the zero fallback to odometry-based TF.
4. `initial_pose_publisher` sees odometry timestamps changing and arms an initial pose publish.
5. If `wait_for_map` is enabled, it waits for a map message.
6. If `wait_for_amcl_active` is enabled, it waits for AMCL lifecycle state `active`.
7. If `wait_for_tf` is enabled, it waits for `odom -> base_link` TF.
8. It publishes `/initialpose` three times with frame `map`.
9. Nav2/AMCL consumes `/initialpose` and initializes localization.

## Launch Arguments

Example:

```bash
ros2 launch amr_pose amr_pose.launch.py \
  x:=1.2 \
  y:=0.5 \
  yaw:=1.57 \
  wait_for_map:=true \
  wait_for_amcl_active:=true \
  wait_for_tf:=true \
  tf_wait_timeout:=3.0
```

Arguments exposed by `amr_pose.launch.py`:

| Argument | Default | Forwarded To |
| --- | --- | --- |
| `x` | `0.0` | `initial_pose_publisher.x` |
| `y` | `0.0` | `initial_pose_publisher.y` |
| `yaw` | `0.0` | `initial_pose_publisher.yaw` |
| `enable_initial_pose_publisher` | `true` | Enables or disables `initial_pose_publisher` |
| `wait_for_tf` | `true` | `initial_pose_publisher.wait_for_tf` |
| `tf_parent_frame` | `odom` | `initial_pose_publisher.tf_parent_frame` |
| `tf_child_frame` | `base_link` | `initial_pose_publisher.tf_child_frame` |
| `tf_wait_timeout` | `3.0` | `initial_pose_publisher.tf_wait_timeout` |
| `odom_topic` | `/odom` | `initial_pose_publisher.odom_topic` |
| `odom_timeout` | `1.0` | `initial_pose_publisher.odom_timeout` |
| `wait_for_map` | `true` | `initial_pose_publisher.wait_for_map` |
| `map_topic` | `/map` | `initial_pose_publisher.map_topic` |
| `wait_for_amcl_active` | `true` | `initial_pose_publisher.wait_for_amcl_active` |
| `amcl_state_service` | `/amcl/get_state` | `initial_pose_publisher.amcl_state_service` |

## Bringup Integration

`amr_bringup.launch.py` includes `amr_pose.launch.py` with these passed values:

```text
x                 := initial_pose_x
y                 := initial_pose_y
yaw               := initial_pose_yaw
wait_for_tf       := true
tf_parent_frame   := odom
tf_child_frame    := base_link
tf_wait_timeout   := 3.0
odom_topic        := /odom
odom_timeout      := 1.0
```

The map and AMCL gates use the `amr_pose.launch.py` defaults:

```text
wait_for_map         := true
map_topic            := /map
wait_for_amcl_active := true
amcl_state_service   := /amcl/get_state
```

This means the initial pose is controlled by the top-level bringup arguments:

```bash
ros2 launch amr_bringup amr_bringup.launch.py \
  initial_pose_x:=0.0 \
  initial_pose_y:=0.0 \
  initial_pose_yaw:=0.0
```

## Debug Commands

Check odometry:

```bash
ros2 topic echo /odom --once
```

Check TF:

```bash
ros2 run tf2_ros tf2_echo odom base_link
```

Check initial pose messages:

```bash
ros2 topic echo /initialpose
```

Check AMCL lifecycle state:

```bash
ros2 lifecycle get /amcl
```

List running nodes:

```bash
ros2 node list | grep -E 'initial_pose_publisher|odom2baselink|odom_tf_publisher'
```

## Notes

- `/initialpose` uses frame `map`, because AMCL expects the initial robot pose in the map frame.
- `initial_pose_publisher` publishes three messages to make startup more tolerant of subscriber timing.
- The default publish condition is `/odom` running, `/map` received, `/amcl` active, and `odom -> base_link` TF available or timed out.
- If TF is not available before `tf_wait_timeout`, the node still publishes the initial pose as long as odometry is running.
- If odometry timestamps stop changing for longer than `odom_timeout`, the publisher resets and waits for odometry to restart.
