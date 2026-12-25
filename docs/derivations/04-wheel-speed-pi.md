# 04. The wheel-speed loop

Code: `sim/src/rover_sim/control.py`, `firmware/rover-control`. One loop per side: the two motors of
a side share a driver, so they share a duty, and the measured speed is the mean of their encoders.

## Motor model

From duty to rim speed a geared DC motor is close to first order:

$$G(s) = \frac{K}{\tau s + 1}$$

- $K$: rim speed at full duty. From the seller's no-load speed, 128 rpm, and the 40 mm radius:
  $128/60 \cdot 2\pi \cdot 0.040 = 0.53617$ m/s, so $K = 0.53617$ mm/s per per-mille of duty.
- $\tau = 0.08$ s: a guess for the loaded robot, `[measure]` with the step test of
  `docs/04-encoder-and-motor-bring-up.md`.

Both are wrong in a known direction: on the floor the robot is slower than no-load, and the battery
is not always 12 V. The loop must tolerate that, and the test below runs it on a motor 20 percent
weaker than the model with a deadband.

## PI by pole-zero cancellation

$C(s) = k_p + k_i/s = k_p (s + 1/T_i)/s$ with $T_i = k_p/k_i$. Choosing $T_i = \tau$ cancels the
motor pole and leaves the open loop $k_p K / (\tau s)$, so the closed loop is first order with time
constant $\tau_c = \tau / (k_p K)$. Solving for a chosen $\tau_c = 0.12$ s:

$$k_p = \frac{\tau}{K \tau_c} = \frac{0.08}{0.53617 \cdot 0.12} = 1.2434 \ \frac{\text{per-mille}}{\text{mm/s}}, \qquad
k_i = \frac{1}{K \tau_c} = 15.542 \ \frac{\text{per-mille}}{\text{mm}}$$

$\tau_c$ is slower than the motor on purpose: the wheel speed is measured over an 80 ms window (page
06), which is a delay of about 40 ms in the loop, and a slower loop does not fight it.

## Feed-forward and a reference model

Most of the duty is known in advance: $u_\text{ff} = k_\text{ff}\,v^*$ with
$k_\text{ff} = 1/K = 1.8651$. The PI only corrects what the model gets wrong.

With feed-forward a second problem appears. At a step the motor needs $\tau$ to arrive, and during
that time the error against the raw target is large, so the integral charges and the speed
overshoots. The first version overshot by 9 percent in simulation. The fix: the PI does not compare
against the target but against where a perfect motor would be on its way there,

$$v_m \leftarrow v_m + \alpha\,(v^* - v_m), \qquad \alpha = 1 - e^{-T/\tau} = 1 - e^{-0.25} = 0.2212$$

$$e = v_m - v, \qquad u = k_\text{ff}\,v^* + k_p\,e + I, \qquad I \leftarrow I + k_i\,e\,T$$

A motor that matches the model produces $e = 0$ all the way and the integral never moves.

## Saturation

The output is clamped to $\pm 1000$. While it is clamped and the error pushes further out, the
integral is not updated (conditional integration). At a target of zero with the wheel stopped the
integral is cleared, so a stale integral cannot make the robot creep.

## When the battery cannot give the speed

500 mm/s needs $500/K = 932.5$ per-mille of 12 V, without any load. A 3S pack is between 12.6 V and
the 9.9 V where the robot refuses to drive, and the floor takes its part, so at full stick a side
runs out of duty in normal use. If only the outer wheels of a curve run out, the inner ones still
get what they ask for and the curve opens. In the simulation of `olivaw-twin`, asking for 400 and
500 mm/s, the curvature was 0.66 of the asked one at 12.6 V and 0.02 at 10.5 V: a straight line.

So both targets are multiplied by the same share $\sigma \le 1$. The path stays, the robot is only
slower on it. $\sigma$ needs no voltage reading. The controller knows what each side needs beyond the
feed-forward, its correction $c = k_p e + I$ of the last tick, and asks that the sum just fits:

$$k_\text{ff}\,\sigma\,|v^*_i| + c_i\,\operatorname{sign} v^*_i \le 1000 \quad\Rightarrow\quad
\sigma = \min_i \frac{1000 - c_i \operatorname{sign} v^*_i}{k_\text{ff}\,|v^*_i|}, \qquad \sigma_\text{min} \le \sigma \le 1$$

The side that is short then sits exactly at full duty and is not clamped, so its integral keeps
working. With $v_\infty$ the speed it really reaches at full duty, $\dot I = k_i(\sigma v^* - v_\infty)$ and
$\sigma v^* = (1000 - I)/k_\text{ff}$: first order, with the rate $k_i/k_\text{ff} = 8.33$ 1/s. That is the
$\tau_c = 0.12$ s of the loop itself, so nothing new has to be tuned.

$\sigma_\text{min} = 0.5$ stops the integral from charging without end while a wheel is blocked: below it the
output is clamped as before. The stall rule looks at the speed that was asked for, not at the shrunk one.

## Worked numbers

First tick of a step from rest to 300 mm/s, measured speed 0:

$$v_m = 0.2212 \cdot 300 = 66.36, \quad u = 1.8651 \cdot 300 + 1.2434 \cdot 66.36 + 0 = 559.53 + 82.51 = 642.0, \quad I = 15.542 \cdot 66.36 \cdot 0.02 = 20.63$$

The share, with targets of 400 and 500 mm/s and corrections of 60 and 100 per-mille:
left $(1000 - 60)/(1.8651 \cdot 400) = 1.2600$, right $(1000 - 100)/(1.8651 \cdot 500) = 0.96510$, so
$\sigma = 0.96510$ and the targets become 386.0 and 482.5 mm/s: still 4 to 5.

Where it settles at 10.5 V without load: $K = 0.53617 \cdot 10.5/12 = 0.46915$, so the right side gives
469.15 mm/s, $\sigma = 0.9383$ and the left side gets 375.3 mm/s.

`test_04_speed_share` and `derivation_04_speed_share` assert these; `fixtures/share.json` pins both
languages to one closed-loop trace at 10.5 V. `test_04_pi_gains` and `derivation_04_gains` assert the gains; the Rust controller reproduces a 120
tick closed-loop trace from `fixtures/pi.json`.

## In simulation

`uv run rover pi`: on a motor 20 percent weaker than modelled, with a deadband of 80 per-mille, the
step to 300 mm/s shows no overshoot, no steady-state error and reaches 63 percent in 0.08 s. The
roadmap asks for less than 5 percent steady-state error.

![Step response of the wheel-speed loop, simulation](../images/pi-step.png)

The gains are computed from `hardware/params.toml` by `sim/src/rover_sim/codegen.py` and written to
`firmware/rover-params`. They are not typed anywhere by hand, and they change when the measured
$K$ and $\tau$ replace the seller's.

## The safety contract around the loop

`rover-core` wraps the two loops: the command watchdog, the ramp, the emergency stop and the fault
monitor decide the target the loop sees, and a released driver resets the loop. See `docs/safety.md`.
