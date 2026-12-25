# 02. The odometry EKF

Code: `sim/src/rover_sim/ekf.py`, `firmware/rover-ekf`. Parameters: `[ekf]` in `hardware/params.toml`.

## What each sensor is good at

| Sensor | Good | Bad |
| --- | --- | --- |
| Encoders, forward speed | Accurate: slip along the direction of travel is a fraction of a percent | Nothing worth modelling at this speed |
| Encoders, yaw rate | Exactly zero when no wheel moves | Wrong by the unknown, changing $\chi$ of page 01 in every turn |
| Gyro z | Does not care about the floor | Has a bias of up to a few deg/s that drifts with temperature, and a scale error of up to 3 percent |

So: distance from the encoders, heading from the gyro, and the gyro's bias from the moments when the
encoders prove the robot is standing still.

## State and motion model

$$\mathbf{x} = \begin{bmatrix} x & y & \theta & v & \omega & b \end{bmatrix}^\top$$

$b$ is the gyro bias. Between measurements the twist is constant, the pose moves along the arc with
the midpoint rule of page 01, and the bias stays:

$$x' = x + vT\cos\phi, \quad y' = y + vT\sin\phi, \quad \theta' = \theta + \omega T, \qquad \phi = \theta + \tfrac{1}{2}\omega T$$

The Jacobian $F = \partial \mathbf{x}' / \partial \mathbf{x}$ is the identity plus

$$F_{x\theta} = -vT\sin\phi, \quad F_{xv} = T\cos\phi, \quad F_{x\omega} = -\tfrac{1}{2} v T^2 \sin\phi$$

$$F_{y\theta} = vT\cos\phi, \quad F_{yv} = T\sin\phi, \quad F_{y\omega} = \tfrac{1}{2} v T^2 \cos\phi, \quad F_{\theta\omega} = T$$

and the covariance grows as $P' = F P F^\top + Q$ with a diagonal $Q$:

| Term | Value per step | Meaning |
| --- | --- | --- |
| $Q_{xx} = Q_{yy}$ | $\sigma_s^2 T$, $\sigma_s = 0.004$ m/$\sqrt{\text{s}}$ | Sideways creep nobody measures |
| $Q_{vv}$ | $(\sigma_a T)^2$, $\sigma_a = 1.5$ m/s² | The speed may change by this much in a step |
| $Q_{\omega\omega}$ | $(\sigma_\alpha T)^2$, $\sigma_\alpha = 8$ rad/s² | The same for the yaw rate |
| $Q_{bb}$ | $\sigma_w^2 T$, $\sigma_w = 5 \times 10^{-5}$ rad/s/$\sqrt{\text{s}}$ | Bias random walk |

## Measurements

All three are scalar, so the update needs no matrix inverse. For a measurement $z = \mathbf{h}^\top
\mathbf{x} + \text{noise}$ of variance $R$:

$$\nu = z - \mathbf{h}^\top\mathbf{x}, \quad S = \mathbf{h}^\top P \mathbf{h} + R, \quad \mathbf{k} = \frac{P\mathbf{h}}{S}, \quad
\mathbf{x} \leftarrow \mathbf{x} + \mathbf{k}\,\nu, \quad P \leftarrow P - \mathbf{k}\,(P\mathbf{h})^\top$$

$P$ is made symmetric again after each update, because single-precision rounding breaks the symmetry
a little every step.

1. **Encoder speed**, every tick: $\mathbf{h}$ picks $v$, $R = (0.01 \ \text{m/s})^2$.
2. **Gyro**, every tick: $z = \omega + b$, so $\mathbf{h}$ has ones at $\omega$ and $b$;
   $R = (0.0014 \ \text{rad/s})^2$, the data-sheet noise density of 0.01 deg/s/$\sqrt{\text{Hz}}$
   over the 41 Hz filter. The raw gyro is first divided by the calibrated scale (page 03).
3. **Encoder yaw rate**, only in two cases:
   - *at rest*: no wheel produced a count for a whole speed window (80 ms). Then $\omega = 0$ with
     $R = (0.001)^2$. Together with the gyro update this makes the bias observable: the gyro reads
     $b$ and nothing else.
   - *no gyro* (IMU fault): $R = 0.02^2 + (0.25\,|\omega|)^2$, the honest size of the skid-steer error.

## Why the encoder yaw rate is left out while moving

The first version fused it always, with a large variance. The simulated square came out worse than
the gyro alone. The reason: the encoder yaw error in a turn is not noise around zero. It is the same
sign for the whole turn (the track factor is wrong by the same amount). A Kalman filter that is told
"white noise" averages it against the gyro, cannot make them agree, and puts the difference where
the model allows a slow change: the gyro bias. After each corner the bias estimate was off, and the
heading drifted on the next straight. Leaving the measurement out while a healthy gyro is present
removes the mechanism. The encoder yaw rate still does what only it can do: say "zero" at rest.

## Worked numbers

Start: $\mathbf{x} = 0$, $P = \operatorname{diag}(10^{-6}, 10^{-6}, 10^{-6}, 10^{-4}, 10^{-4}, 4 \times 10^{-4})$
(1 mm, 1 mm, 1 mrad, 0.01 m/s, 0.01 rad/s, and 0.02 rad/s for the bias: the data sheet allows 5 deg/s
at the worst, the usual part is near 1 deg/s).

**Predict**, $T = 0.02$. With $v = \omega = 0$ and $\theta = 0$, $F$ is the identity plus $F_{xv} = T$
and $F_{\theta\omega} = T$:

$$P_{xx} = 10^{-6} + T^2 \cdot 10^{-4} + 0.004^2 \cdot 0.02 = 10^{-6} + 4 \times 10^{-8} + 3.2 \times 10^{-7} = 1.36 \times 10^{-6}$$

$$P_{vv} = 10^{-4} + (1.5 \cdot 0.02)^2 = 1.0 \times 10^{-3}, \qquad P_{\omega\omega} = 10^{-4} + (8 \cdot 0.02)^2 = 0.0257$$

**Encoder speed** $z = 0.3$ m/s: $S = 10^{-3} + 10^{-4}$, $k_v = 0.90909$, so $v = 0.272727$ and
$P_{vv} = 10^{-3}(1 - 0.90909) = 9.0909 \times 10^{-5}$. The yaw rate is untouched: $\omega = 0$.

**Gyro** $z = 0.01$ rad/s: $S = 0.0257 + 4 \times 10^{-4} + 1.96 \times 10^{-6} = 0.026102$,
$k_\omega = 0.0257 / 0.026102 = 0.98460$ and $k_b = 4 \times 10^{-4} / 0.026102 = 0.015325$, so
$\omega = 0.0098460$ rad/s and $b = 0.00015325$ rad/s. Almost all of the reading is believed to be
rotation, because nothing has yet said the robot is at rest.

`test_02_first_predict_and_updates` asserts these. The Rust filter is pinned to the Python one by
`fixtures/ekf.json`, a short simulated run they must reproduce to $10^{-4}$ on every state
(`replay_matches_the_reference`), and `derivation_02_first_tick` asserts the numbers above in Rust.

## Is the filter honest about its own error?

The normalised estimation error squared of the pose, $\epsilon = \mathbf{e}^\top P_{3\times3}^{-1}
\mathbf{e}$, has mean 3 when the covariance is right (Bar-Shalom et al., in `docs/papers`). Over 10
simulated laps of the 4 m square the mean at the finish is 3.46, inside the 95 percent band 1.68 to
4.70 for the mean of 10 samples. The process noise values above were chosen to get there. On the real robot they
are `[measure]`: the square test (`docs/06-the-square-test.md`) repeats this check with a tape.

## Limits

- Heading is still dead reckoning. The gyro's scale error (calibrated to about 0.1 percent in
  simulation) and bias drift between stops accumulate. Only the map (scan matching in the hub) can
  remove that; this filter's job is to hand the scan matcher a good first guess.
- No accelerometer, no roll or pitch: the floor is assumed flat.
- Wheels that spin are believed. The fault rule of page 07 stops the robot when the gyro contradicts
  the wheels. Four wheels spinning straight ahead contradict nothing here, and the pose runs on.
