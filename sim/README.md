# rover-sim

The Olivaw Rover before it exists: a skid-steer simulator with slip and encoder noise, the reference
odometry and EKF the firmware is pinned to, the UMBmark experiment and the calibration procedure.

Nothing here was measured on the robot. The simulator's "true" slip, wheel radii and gyro errors are
assumptions in `src/rover_sim/model.py` (`Truth`); the real values come from `docs/05-odometry-calibration.md`.

```sh
uv sync
uv run pytest            # derivation numbers, roadmap criteria, generated files are current
uv run ruff check src tests
uv run rover codegen     # hardware/params.toml -> firmware/rover-params/src/lib.rs
uv run rover fixtures    # fixtures/*.json, shared with the Rust tests
uv run rover umbmark     # the calibration procedure on a simulated 4 x 4 m square
uv run rover square      # closure error and NEES, encoders only against the EKF
uv run rover pi          # wheel-speed loop: gains and step response
uv run rover plots       # docs/images/*.png
uv run rover calibrate runs/manifest.toml    # the same calibration from logs of the real robot
uv run rover closure runs/manifest.toml      # the square test from the same logs: encoders only against the EKF
```

| File | What it holds |
|---|---|
| `params.py` | reads `hardware/params.toml`, the only source of numbers |
| `quadrature.py` | decoder table, counter wrap, windowed wheel speed |
| `odometry.py` | skid-steer dead reckoning (derivation 01) |
| `ekf.py` | six-state EKF: pose, speed, yaw rate, gyro bias (derivation 02) |
| `calibration.py` | straight run, ten spins, UMBmark (derivation 03) |
| `control.py` | motor model, PI design, discrete controller (derivation 04) |
| `deskew.py` | lidar scan deskew (derivation 05) |
| `model.py` | the simulated rover and the hand-driven path follower |
| `replay.py`, `experiment.py` | run a log through the estimators; the square test |
| `logio.py` | JSON-lines logs of the `odom_raw` topic |
| `proto.py`, `fixtures.py`, `codegen.py`, `plots.py`, `cli.py` | frames, shared fixtures, generated constants, figures, commands |
