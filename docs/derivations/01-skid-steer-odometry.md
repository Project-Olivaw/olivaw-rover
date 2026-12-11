# 01. Skid-steer odometry

Code: `sim/src/rover_sim/odometry.py`, `firmware/rover-odometry`.

## From counts to metres

A motor turn gives 11 pulses per channel. Counting every edge of both channels gives 4 counts per
pulse, and the gearbox turns the wheel once per 46.8 motor turns:

$$N = 11 \cdot 4 \cdot 46.8 = 2059.2 \ \text{counts per wheel turn}$$

With a wheel of radius $r = 0.040$ m, one count is

$$m = \frac{2 \pi r}{N} = \frac{0.251327}{2059.2} = 1.22051 \times 10^{-4} \ \text{m}$$

The gear ratio and the pulse count are the seller's `[measure]`; the wheel radius is the printed one.
None of this needs to be exact: the calibration (page 03) replaces $m$ per side with a measured value.

Each side has two wheels joined to one driver. The side's travel is the mean of its two encoders,

$$d_L = m_L \, \frac{c_{FL} + c_{RL}}{2}, \qquad d_R = m_R \, \frac{c_{FR} + c_{RR}}{2}$$

where $c$ is the count difference over one control period. The difference between the two wheels of
a side is not used for the pose; it is a fault signal (`docs/safety.md`).

## Why the track is not the track

On a differential-drive robot the two wheels roll without slipping, and the yaw is
$\Delta\theta = (d_R - d_L)/B$ with $B$ the distance between the wheels. A skid-steer robot cannot
turn without dragging its wheels sideways. Seen from above, each side behaves as if it touched the
floor at one point, the instantaneous centre of rotation of that side, and those two points lie
further apart than the wheels (Mandow et al. 2007, Martinez et al. 2005, in `docs/papers`). For a
symmetric robot the model keeps the differential-drive form with an effective track

$$B_\text{eff} = \chi \, B, \qquad \chi \ge 1$$

$$\Delta s = \frac{d_R + d_L}{2}, \qquad \Delta\theta = \frac{d_R - d_L}{B_\text{eff}}$$

$\chi$ depends on the floor, the tyres and where the mass sits. It is not computed: it is measured
(page 03), and it is the main reason this robot carries a gyro (page 02). The simulator assumes
$\chi = 1.45$ with a slow random variation; the real value is `[measure]`.

## Integrating the pose

Over one period the robot is taken to move on a circular arc. Using the heading at the middle of the
step gives the chord of that arc exactly in direction and to second order in length:

$$x \leftarrow x + \Delta s \cos\left(\theta + \tfrac{\Delta\theta}{2}\right), \quad
y \leftarrow y + \Delta s \sin\left(\theta + \tfrac{\Delta\theta}{2}\right), \quad
\theta \leftarrow \theta + \Delta\theta$$

The true chord is $\Delta s \cdot \operatorname{sinc}(\Delta\theta/2)$ long. At the largest yaw per
tick this robot can produce (about 0.08 rad) the factor differs from 1 by $3 \times 10^{-4}$, below
the encoder resolution, so the code does not compute it. The heading is kept in $(-\pi, \pi]$.

The twist the encoders report is $v = \Delta s / T$ and $\omega = \Delta\theta / T$.

## Worked numbers

One period with 80 counts on the left, 100 on the right, $B_\text{eff} = 0.27$ m, starting at the
origin:

| Quantity | Value |
| --- | --- |
| $d_L = 80\,m$ | 0.0097641 m |
| $d_R = 100\,m$ | 0.0122051 m |
| $\Delta s$ | 0.0109846 m |
| $\Delta\theta = 0.0024410 / 0.27$ | 0.0090408 rad |
| $x = \Delta s \cos(0.0045204)$ | 0.0109845 m |
| $y = \Delta s \sin(0.0045204)$ | 0.0000497 m |
| $v = \Delta s / 0.02$ | 0.54923 m/s |
| $\omega = \Delta\theta / 0.02$ | 0.45204 rad/s |

`test_01_one_tick_of_odometry` (Python) and `derivation_01_one_tick` (Rust, `rover-odometry`) assert these values.

## What this model leaves out

- Sideways creep in a turn, forward slip under acceleration, a floor that changes $\chi$ from one
  room to the next. The simulator has all three, and they are why the closed square does not close.
- The lidar is 41 mm ahead of the robot centre. The pose here is the centre between the four wheels.
