# 06. The square test

The measurement the project exists for: on a closed 4 x 4 m square, how far from the start does the
robot believe it is when it is back on the mark, with encoders alone and with the gyro fused in?

Not done yet. This page is the protocol and the simulated prediction.

## Protocol

1. Calibrate first ([05](05-odometry-calibration.md)) and flash the calibrated firmware.
2. The same tape square. Ten laps, alternating direction, one recording of
   `olivaw/rover-01/odom_raw` per lap, three seconds of standing still at the start of each.
3. Each lap ends on the start mark. Measure where the robot really stopped relative to the mark and
   write it into the manifest as `end_pose` (x forward, y left, metres; heading in radians).
4. Film one lap from above if possible: it is the evidence for the roadmap.

```sh
cd sim
uv run rover closure ../runs/square/manifest.toml
```

The command replays every lap twice from the same counts and gyro samples: once through the
encoder-only odometry of [derivation 01](derivations/01-skid-steer-odometry.md), once through the
EKF of [derivation 02](derivations/02-ekf.md). It uses the `[calibration]` in
`hardware/params.toml`. It prints the mean and worst closure error of each and their ratio.

Both estimates come from one recording, so the comparison is fair: same floor, same slips, same
driver.

## Criteria

| Roadmap criterion | Pass |
| --- | --- |
| Closure with fusion against encoders only | Ratio under 0.5 |
| The filter knows its own error | Final pose error inside the filter's own 95 percent region on at least 8 of 10 laps (the command counts them) |

The replay runs at the log's 10 Hz, the robot's filter at 50 Hz. The firmware's own estimate is in
`olivaw/rover-01/odom`; its last sample of each lap should agree with the replay to a few
centimetres. If it does not, that difference is the finding.

## What the simulator predicts

`uv run rover square`: ten laps of 16 m with the calibration of page 05.

| | Mean closure | Worst |
| --- | --- | --- |
| Encoders only | 43.5 cm | 77.3 cm |
| EKF with gyro | 6.5 cm | 14.4 cm |

Ratio 0.15. Pose NEES at the finish 3.46, inside the 95 percent band of 1.68 to 4.70.

![Square test, simulation](images/square-test.png)

Read it as a prediction with wide error bars. The simulated floor has a track factor that wanders
by 5 percent and a gyro with the data sheet's noise; a real floor may be kinder or worse, and the
real gyro's bias moves with temperature. If the real ratio is above 0.5, look first at the gyro
bias between stops (does the robot stand still long enough for the filter to learn it?) and at the
gyro scale.

## After the test

Write the measured numbers into this page under a heading "Measured", with the date, the floor and
the firmware commit, and leave the simulated table next to them.
