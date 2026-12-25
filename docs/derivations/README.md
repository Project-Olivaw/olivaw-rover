# Derivations

The rover's own mathematics, worked out before any code was written. Each page ends in numbers
computed by hand; the tests assert the same numbers, so a page and its code cannot drift apart.

| Page | What it derives | Reference code | Firmware crate | Tests that hold the numbers |
| --- | --- | --- | --- | --- |
| [01](01-skid-steer-odometry.md) | Pose from wheel travel on a skid-steer robot | `sim/src/rover_sim/odometry.py` | `rover-odometry` | `test_01_one_tick_of_odometry`, `rover-odometry/tests` |
| [02](02-ekf.md) | The six-state EKF that fuses encoders and gyro | `ekf.py` | `rover-ekf` | `test_02_first_predict_and_updates`, `rover-ekf/tests` |
| [03](03-calibration-umbmark.md) | Wheel size, effective track and gyro scale from data | `calibration.py` | none (runs on the computer) | `test_03_umbmark_formulas`, `test_estimation.py` |
| [04](04-wheel-speed-pi.md) | The wheel-speed loop | `control.py` | `rover-control` | `test_04_pi_gains`, `rover-control/tests` |
| [05](05-scan-deskew.md) | Lidar scan deskew with the estimated twist | `deskew.py` | `rover-deskew` | `test_05_deskew_points`, `rover-deskew/tests` |
| [06](06-quadrature-and-speed.md) | Quadrature counting and speed resolution | `quadrature.py` | `rover-encoder` | `test_06_quadrature_resolution`, `rover-encoder/tests` |
| [07](07-holding-and-slip.md) | What a shorted motor holds on a slope; wheels that turn without moving the robot | `holding.py` | `rover-core` | `test_07_creep_on_a_slope`, `test_07_yaw_gap`, `rover-core/tests/slip.rs` |

Everything here is theory and simulation. No number on these pages was measured on the robot,
because the robot is not built. Where a page uses a motor or sensor value, it is the seller's or the
data sheet's, and `hardware/params.toml` marks it `[measure]`.

Symbols used on every page: $x, y$ position in metres in the frame the robot booted in (x forward,
y left), $\theta$ heading counter-clockwise in radians, $v$ forward speed, $\omega$ yaw rate, $T$ the
control period (0.02 s).
