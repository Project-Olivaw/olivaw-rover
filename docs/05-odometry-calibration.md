# 05. Odometry calibration

Three experiments, a tape measure, and one command. The mathematics is in
[derivation 03](derivations/03-calibration-umbmark.md). The procedure has been run in simulation
only (`uv run rover umbmark`); the numbers it prints there are in the last section.

Four parameters come out, for `[calibration]` in `hardware/params.toml`: `wheel_scale_left`,
`wheel_scale_right`, `track_factor` and `gyro_scale`. Until then they are all 1.0 and the robot
believes it turns about 45 percent more than it does (a guess: the simulator's assumption).

## What you need

- The lower deck is enough: four drive units, ESP32, IMU, motor pack. No lidar, no Jetson.
- A hard, uniform floor with 5 x 5 m free. Calibrate on the floor the robot will map: the track
  factor belongs to the floor as much as to the robot.
- Masking tape: a 4 x 4 m square, corners square (check that both diagonals are 5.657 m), and a
  start mark with a direction.
- Wi-Fi configured ([03](03-flash.md)) and any MQTT client that can write a topic to a file. With
  the Mosquitto tools and the hub's broker, for example (not run by us):

```sh
mosquitto_sub -h <hub address> -t olivaw/rover-01/odom_raw > runs/straight.jsonl
```

Each line is one sample at 10 Hz: `{"t_ms": ..., "counts": [fl, rl, fr, rr], "gyro_yaw_e4rad": ...}`.
Start each recording with the robot **standing still for three seconds**: the spin calibration
takes the gyro bias from that pause.

## The three runs

| Run | Drive | Write down |
| --- | --- | --- |
| Straight | 4 m along one side of the square, slowly, as straight as the tape | The distance between start and stop, to the millimetre |
| Spin | Ten full turns on the spot, counter-clockwise, about 1 rad/s, stopping on the start direction | The number of turns. If it stopped a little off, the angle |
| Square | The square, five laps clockwise and five counter-clockwise, **one lap per file**, each lap ending on the start mark facing the start direction | Where the robot actually stopped relative to the mark, if not on it: x forward, y left in metres, heading in radians |

Drive the square by hand with the app, following the tape with the centre of the robot. The tape is
the ground truth; how well you steer does not matter, where you stop does.

## The manifest

`runs/manifest.toml` (the folder is ignored by git):

```toml
[straight]
file = "straight.jsonl"
distance_m = 3.982

[spin]
file = "spin.jsonl"
turns = 10.0

[square]
side_m = 4.0
cw = [
  { file = "cw1.jsonl" },
  { file = "cw2.jsonl", end_pose = [0.02, -0.01, 0.0] },
]
ccw = [
  { file = "ccw1.jsonl" },
]
```

## Run it

```sh
cd sim
uv run rover calibrate ../runs/manifest.toml
```

It prints the systematic error before and after the square step, the scatter, and four lines to
paste into `[calibration]`. Then:

```sh
uv run rover codegen                      # firmware constants follow
cd ../firmware/rover-fw && cargo run --release
```

## Reading the result

- `track_factor` between about 1.2 and 1.8 is what the literature reports for skid-steer robots.
  Outside that, suspect the spin count or a slipping wheel.
- `gyro_scale` within 3 percent of 1: the sensor's tolerance.
- The wheel scales within 2 percent of 1 and of each other.
- **Scatter larger than the remaining systematic error is expected.** It is the part of skid steer
  that no constant describes. The gyro deals with it: [06](06-the-square-test.md).
- Roadmap criterion: the systematic error after calibration is less than half of the error before.

## What the simulator gives

With an assumed truth of track factor 1.45, tyres 0.5 percent larger and smaller than nominal and a
gyro scale of 1.02:

| Parameters | Systematic error, E max (m) | Scatter (m) |
| --- | --- | --- |
| As designed | 4.09 | 0.43 |
| After the straight line and the spin | 1.65 | 0.48 |
| After the square | 0.22 | 0.47 |

![UMBmark clusters, simulation](images/umbmark.png)

Found: track factor 1.438, gyro scale 1.0205. A simulation recovering the numbers that were put
into it proves the algebra and the code, not the robot.
