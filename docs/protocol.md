# Protocol

The rover keeps the car's contract byte for byte (`olivaw-fw/olivaw-proto`) and adds to it. A
client written for the car drives the rover without changes. Code: `firmware/rover-proto`, mirrored
in `sim/src/rover_sim/proto.py` and pinned by `fixtures/proto.json`.

## Bluetooth LE

Advertised name `OLIVAW-ROVER`. Service `12345678-1234-5678-1234-56789abcdef0`, as on the car.

| Characteristic | UUID ends in | Direction | Content |
| --- | --- | --- | --- |
| Drive | `def1` | write | ASCII `"<left>,<right>"`, per-mille, -1000 to 1000 |
| Telemetry | `def2` | notify, 5 Hz | The car's 19-byte frame, version 1 |
| Control | `def3` | write | Opcodes below |
| **Odometry** | `def4` | notify, 5 Hz | 20 bytes, new |
| **Health** | `def5` | notify, 1 Hz | 16 bytes, new |

The standard Battery Service reports the motor pack.

**Drive means speed here.** 1000 is `drive.max_speed_mm_s` (500 mm/s) at the wheels of that side,
held by the PI loop. On the car it was duty.

| Control opcode | Meaning on the rover |
| --- | --- |
| `0x01` | Emergency stop: brake and latch |
| `0x02` | Clear the emergency stop and the latched faults |
| `0x10` / `0x11` | Lidar on / off |
| `0x20` / `0x21` | MQTT publishing on / off |
| `0x30` + u16 | The car's "max duty": on the rover a **speed cap** in per-mille of the maximum speed |

## Odometry frame (20 bytes, little-endian)

| Offset | Type | Field |
| --- | --- | --- |
| 0 | u8 | Version, 1 |
| 1 | u8 | Flags: 1 fused with the gyro, 2 moving, 4 at rest (all wheels still for a speed window) |
| 2 | u32 | Milliseconds since boot |
| 6 | i32 | x, millimetres, forward at boot |
| 10 | i32 | y, millimetres, left at boot |
| 14 | i16 | Heading, 1e-4 rad, counter-clockwise, within plus or minus 31416 |
| 16 | i16 | Forward speed, mm/s |
| 18 | i16 | Yaw rate, mrad/s |

## Health frame (16 bytes, little-endian)

| Offset | Type | Field |
| --- | --- | --- |
| 0 | u8 | Version, 1 |
| 1 | u8 | Faults: 1 stall, 2 over-current, 4 encoder, 8 IMU, 16 compute battery low, 32 slip |
| 2 | u16 | Compute pack, millivolts (0: divider not wired) |
| 4 | u16 x 2 | Current of the left and right driver, milliamperes |
| 8 | i16 x 4 | Wheel speeds, mm/s: front left, rear left, front right, rear right |

A decoder must accept longer frames (a later version may append fields) and refuse an unknown
version byte. Both rules are tested.

## MQTT

Topics `olivaw/<car_id>/...` with `car_id = "rover-01"`.

| Topic | Payload | Rate | From |
| --- | --- | --- | --- |
| `status` | `online`, retained; `offline` as last will | on change | car |
| `telemetry` | The car's telemetry, JSON | 1 Hz | car |
| `scan` | One rotation, postcard-encoded, angles increasing | 10 Hz | car (deskewed on the rover) |
| `cmd` | Subscribed: drive frames and control opcodes | | car |
| `odom` | The odometry frame's fields as JSON | 10 Hz | new |
| `health` | The health frame's fields as JSON | 1 Hz | new |
| `odom_raw` | `{"t_ms", "counts": [fl, rl, fr, rr], "gyro_yaw_e4rad"}` | 10 Hz | new |

`odom_raw` is what the calibration reads: cumulative counts with the wheel signs applied and no
calibration, and the raw gyro z integrated on the robot (no bias removed, no scale applied), so a
10 Hz log loses nothing between samples.

## Compatibility

- olivaw-pilot: drives the rover after setting the device name. It does not read `def4` and `def5`.
- olivaw-hub: maps from the rover's scans. It ignores `odom`, `health` and `odom_raw`.
- Nothing in `olivaw-fw` was changed.
