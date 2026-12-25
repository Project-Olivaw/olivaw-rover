# Design notes

What was chosen and why, in the order the decisions were made. "Measured" appears nowhere on this
page: nothing has been.

## Estimation

- **Six states, three scalar measurements.** Pose, speed, yaw rate and gyro bias. Scalar updates
  need no matrix inverse, which keeps the filter small enough to read and to run in single
  precision on the ESP32 at 50 Hz. Derivation 02.
- **The encoder yaw rate is not fused while moving.** It was, at first. The skid-steer yaw error is
  a bias during a turn, not noise, and the filter pushed it into the gyro bias. Now the encoders
  give distance always and "zero rotation" only at rest. The simulated closure improved from worse
  than gyro-only to 6.5 cm.
- **The gyro bias is learned at rest**, when no wheel has produced a count for 80 ms.
- **Calibration on a computer, not on the robot.** The robot records counts and raw gyro yaw; a
  Python command computes four numbers; they go back through `params.toml`. The firmware stays
  free of procedure code, and the same command runs on simulated logs in the tests.
- **UMBmark re-derived for a hand-driven robot.** The original analysis assumes the robot follows
  its own odometry. Here a person follows tape, so the path closes and the odometry does not.
  Derivation 03 works that case out; the result has the same structure.

## Control

- **One speed loop per side**, not per wheel: a side shares one driver. Front and rear encoders are
  averaged for control and compared for fault detection.
- **Feed-forward plus PI against a reference model.** Plain PI with feed-forward overshot by 9
  percent on a weak motor in simulation; comparing against where a model motor would be removes
  the overshoot without slowing the response. Derivation 04.
- **Commands are speeds.** The car's per-mille commands meant duty. The rover keeps the wire format
  and changes the meaning to per-mille of 500 mm/s, so existing clients work and a command means
  the same on a full and on a half-empty pack.

## Electronics

- **Two rails.** The car reset its computer when the motors stalled. Separate packs, common ground.
- **BTS7960 instead of L298N.** No 1.4 V drop, current sensing, and far more current than four
  JGA25 need. The price is a module with undocumented details (logic supply, sense resistor), which
  `docs/02` turns into measurements to make first.
- **The ESP32's pulse counters count the encoders.** Four units, hardware glitch filter, no
  interrupts at 4000 edges per second per wheel.
- **Pins kept from the car where the job is the same** (motor inputs, lidar, battery, LED), so one
  wiring habit serves both robots.
- **A 5 V 9 A converter for the Jetson** in place of the MP1584EN modules that were bought for it:
  they give about 2 A continuous and the Jetson needs up to 4 A.
- **No cable between the Jetson and the ESP32.** Wi-Fi and MQTT, as on the car. It costs latency
  and buys independence: either half works without the other.

## Mechanics

- **Four identical drive units.** One mount, one wheel, one tyre design; the right side is the left
  side turned around. A broken part has three spares on the robot.
- **Motors across the robot under the lower deck**, two per axle, facing each other with 26 mm
  between them. It sets the track at 188 mm.
- **Track wider than the wheelbase** (188 against 144 mm). A skid-steer robot turns more easily,
  with less scrubbing, when it is wider than long.
- **Lidar on a tower in the middle**, its scan plane at 189 mm, 8 mm above the highest other thing
  (the camera at full tilt). Checked by the CAD build at every camera tilt.
- **Batteries low and on the flanks**, one per side to keep the centre of mass on the centre line:
  it comes out at 90 mm height, 12 mm ahead of centre.
- **Printable without supports.** Writing the manual changed three things: the motor screw heads
  sink into a thicker face plate (the wheel runs 1 mm from it), the stiffening rails moved to the
  top of the decks so the bed side is flat, and the power switches moved from under the lidar to
  two tabs at the back where a hand reaches them.
- **Known weak point:** the wheel sits on only about 6 mm of the motor's 4 mm shaft, clamped by one
  screw on the flat. If it works loose, the fix is a hub that reaches over the gearbox boss or a
  metal hub.

## What was left out on purpose

- A magnetometer (the GY-91 has one): indoors, next to four motors, it would do harm.
- Wheel-slip detection from the accelerometer. The gyro shows a slip that turns the robot, or keeps it
  from turning (derivation 07). Four wheels spinning straight against a wall stay unseen, and the
  simulation in `olivaw-twin` has the odometry running on. The accelerometer could see it; not built yet.
- A cable to the Jetson, ROS, and any navigation: later steps of the roadmap.
