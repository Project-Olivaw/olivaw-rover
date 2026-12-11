# 03. Calibration from data

Code: `sim/src/rover_sim/calibration.py`. Procedure on the robot: `docs/05-odometry-calibration.md`.

Four numbers are wrong on a robot that was only designed: metres per count on the left, metres per
count on the right, the effective track $B_\text{eff}$, and the gyro scale. Three experiments find
them, each with a tape measure as the only instrument.

## Step 1. A straight line: metres per count

Drive a measured distance $D$ in a straight line. The odometry reports
$D_\text{odo} = \bar{m} \cdot \bar{c}$, with $\bar{c}$ the mean of the four count totals. Both sides
are scaled by

$$s = \frac{D}{D_\text{odo}}$$

This fixes the mean wheel size. It cannot tell left from right; step 3 does that.

## Step 2. Ten turns on the spot: track and gyro scale

Spin on the spot through a counted number of turns $n$ and stop on the starting mark, so the true
angle is $\Theta = 2\pi n$ without measuring any angle. From page 01,
$\Theta = (d_R - d_L)/B_\text{eff}$, so

$$B_\text{eff} = \frac{d_R - d_L}{\Theta}$$

The gyro integrates to $\Theta_g = \sum (g_k - \hat{b}) T$, with the bias $\hat{b}$ taken from the
second the robot stood still before the spin. The scale is

$$k_g = \frac{\Theta_g}{\Theta}$$

and the firmware divides every gyro sample by it. Ten turns make an error of 5 degrees in the stop
position an error of 0.14 percent.

## Step 3. The square: what is left (UMBmark)

Borenstein and Feng's test drives a square of side $L$ five times clockwise and five times
counter-clockwise and looks at where the odometry says the robot ended. Their analysis is for a
differential-drive robot that follows its own odometry. Here a person drives the robot along tape,
so the true path closes and the odometry does not. The algebra for that case follows.

Two systematic errors are left after steps 1 and 2:

- $a$: the odometry turns each 90 degree corner by $a$ too much (the track is still a little wrong);
- $b$: the odometry bends each straight leg by $b$, counter-clockwise positive (the left and right
  wheels are not the same size).

Take the counter-clockwise square. The true headings of the four legs are $0, \pi/2, \pi, 3\pi/2$.
When leg $k$ starts, the odometry heading is wrong by $(k-1)(a+b)$; along the leg the error grows by
$b$, so its mean over the leg is $e_k = (k-1)(a+b) + b/2$. A leg of length $L$ drawn with a heading
error $e_k$ ends displaced by $L e_k$ at right angles to the leg (small angles). Adding the four:

| Leg | True heading | Displacement of the odometry |
| --- | --- | --- |
| 1 | $0$ | $(0, \; L\,b/2)$ |
| 2 | $\pi/2$ | $(-L(a + 3b/2), \; 0)$ |
| 3 | $\pi$ | $(0, \; -L(2a + 5b/2))$ |
| 4 | $3\pi/2$ | $(L(3a + 7b/2), \; 0)$ |

$$x_\text{ccw} = 2L(a + b), \qquad y_\text{ccw} = -2L(a + b)$$

Clockwise, the corner error changes sign (too much turn is now negative) and the leg bend does not:
$e_k = (k-1)(b-a) + b/2$, headings $0, -\pi/2, \pi, \pi/2$, and the same sum gives

$$x_\text{cw} = 2L(a - b), \qquad y_\text{cw} = 2L(a - b)$$

These are "where the odometry ends minus where the robot ends", averaged over the runs of one
direction. Solving the four equations for the two unknowns, using all four numbers:

$$a = \frac{(x_\text{cw} + x_\text{ccw}) + (y_\text{cw} - y_\text{ccw})}{8L}, \qquad
b = \frac{(x_\text{ccw} - x_\text{cw}) - (y_\text{cw} + y_\text{ccw})}{8L}$$

The corrections:

- A corner the odometry measures as $\pi/2 + a$ was $\pi/2$, and the angle is inversely proportional
  to the track: $B_\text{eff} \leftarrow B_\text{eff}\,(1 + 2a/\pi)$.
- A straight leg bent by $b$ means $d_R - d_L = b\,B_\text{eff}$ over a leg where both sides really
  travelled $L$. With $k = b\,B_\text{eff}/L$, the right-to-left ratio that removes the bend is
  $E = (1 - k/2)/(1 + k/2)$. To keep the mean of step 1: $m_L \leftarrow m_L \cdot 2/(1+E)$ and
  $m_R \leftarrow m_R \cdot 2E/(1+E)$.

The small-angle steps are not exact for a first error of many degrees, so the same ten logs are
evaluated again with the corrected parameters and corrected once more (two rounds in the code).

Borenstein and Feng's summary number is kept: the larger of the two distances from the origin to the
centre of each direction's cluster,

$$E_\text{max,syst} = \max\left(\left\| (x_\text{cw}, y_\text{cw}) \right\|, \left\| (x_\text{ccw}, y_\text{ccw}) \right\|\right)$$

and the scatter around the centres measures what no calibration removes.

## Worked numbers

Cluster centres $(0.2, 0.2)$ m clockwise and $(0.6, -0.6)$ m counter-clockwise on a 4 m square:

$$a = \frac{0.8 + 0.8}{32} = 0.05 \ \text{rad}, \qquad b = \frac{0.4 + 0.4}{32} = 0.025 \ \text{rad}, \qquad E_\text{max,syst} = 0.6\sqrt{2} = 0.8485 \ \text{m}$$

Check against the forward formulas: $2L(a-b) = 0.2$ and $2L(a+b) = 0.6$. With $B_\text{eff} = 0.27$ m:

$$B_\text{eff} \leftarrow 0.27\,(1 + 0.1/\pi) = 0.27859 \ \text{m}, \qquad k = \frac{0.025 \cdot 0.27}{4} = 0.0016875, \qquad E = \frac{0.99915625}{1.00084375} = 0.998314$$

`test_03_umbmark_formulas` asserts these.

## In simulation

`uv run rover umbmark`, with the simulator's assumed truth (left tyre 0.5 percent larger, right 0.5
percent smaller than nominal, $\chi = 1.45 \pm 0.05$, gyro scale 1.02):

| Parameters | $E_\text{max,syst}$ (m) | Scatter (m) |
| --- | --- | --- |
| As designed | 4.09 | 0.43 |
| After straight line and spin | 1.65 | 0.48 |
| After the square | 0.22 | 0.47 |

Found: track factor 1.438 (truth 1.45 on average), gyro scale 1.0205 (truth 1.02), wheel scales
1.0001 and 0.9919 (truth 1.005 and 0.995 before the 0.4 percent forward slip, so a ratio of 0.9900
against 0.9918 found).

Read the last row with care. The scatter, 0.47 m, is larger than the remaining systematic error: on
a skid-steer robot the track factor changes while it drives, and no constant can follow it. That is
the measured (in simulation) reason for the gyro, and page 02 picks up from there. All of these
numbers are from a model whose slip was assumed, not measured.

![UMBmark clusters before and after calibration, simulation](../images/umbmark.png)
