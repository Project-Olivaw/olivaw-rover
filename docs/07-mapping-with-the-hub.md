# 07. Mapping with the hub

What works today, on paper: the rover speaks the car's protocol, so the existing
[olivaw-hub](https://github.com/Project-Olivaw/olivaw-hub) sees it as one more car and maps from
its scans. What is new on the rover (odometry, health) is published too, and the hub ignores it
until it is taught to use it. None of this was run with the rover; the hub and the car's protocol
were verified with recordings and a simulator in their own repositories.

## Run the hub

On a laptop on the same network (or on the Jetson, see `jetson/README.md`):

```sh
cd olivaw-hub
cargo run --release                     # broker on :1883, API and dashboard on :8080
cargo run --release -- --record rover-run1.olivawrec
```

Put that machine's address in `firmware/rover-fw/secrets.toml` as `MQTT_HOST` and flash
([03](03-flash.md)). The rover should appear at `http://<hub>:8080/api/cars` as `rover-01`, and its
map at `/api/cars/rover-01/map.png`.

Switch the lidar on from the app (or `POST /api/cars/rover-01/cmd` with `{"op":"lidar","on":true}`).
Drive slowly for the first map: the hub's scan matcher has no motion prior yet.

## What the rover sends

| Topic | Content | Used by the hub today |
| --- | --- | --- |
| `olivaw/rover-01/status` | `online` / `offline` (last will) | Yes |
| `olivaw/rover-01/telemetry` | The car's telemetry as JSON, 1 Hz | Yes |
| `olivaw/rover-01/scan` | One lidar rotation, **deskewed on the robot**, 10 Hz | Yes |
| `olivaw/rover-01/odom` | Pose and twist from the EKF, 10 Hz | No |
| `olivaw/rover-01/health` | Faults, compute battery, currents, wheel speeds, 1 Hz | No |
| `olivaw/rover-01/odom_raw` | Counts and raw gyro yaw for calibration, 10 Hz | No |

Details: [protocol](protocol.md). The hub's drive command (`{"op":"drive","left":300,"right":300}`)
works unchanged; on the rover the numbers are speeds, 1000 for 500 mm/s.

## The one improvement the car could not have

Scans are corrected for the robot's motion during the 0.1 s sweep before they leave the robot
([derivation 05](derivations/05-scan-deskew.md)). To see what it does, set `DESKEW_SCANS` to `false`
in `firmware/rover-fw/src/config.rs`, map the same room twice while turning on the spot, and compare
the walls. That comparison is roadmap evidence.

## What comes next, and where

These are not in this repository and not started. The order is the roadmap's.

1. **Odometry as the scan matcher's first guess** (`olivaw-slam`, `olivaw-hub`). The SLAM crate
   matches each scan starting from the previous pose. It needs an entry point that takes a guess
   (the pose change the odometry reports between two scans) and the hub needs to subscribe to
   `odom` and pair it with scans by timestamp. Both frames carry the robot's milliseconds since
   boot for that reason. Expected gain: no lost tracking in corridors and fast turns.
2. **Localisation in a finished map** (a future `olivaw-nav`): a particle filter with the odometry
   as motion model and the scan as measurement (Monte Carlo localisation; papers in
   [the reading list](papers/README.md)). The motion model's noise parameters are the ones measured
   in [05](05-odometry-calibration.md) and [06](06-the-square-test.md).
3. **Navigation**: a path on the occupancy grid and a local controller that sends `left,right`
   speeds. The rover's speed loop makes those commands mean something, which the car's duty
   commands did not.
4. **Exploration**: frontier selection on the growing map.
5. **Depth** from the Astra Pro for obstacles the lidar's single plane misses (`jetson/README.md`).

Each step has a measurable criterion in the roadmap; none is claimed here.
