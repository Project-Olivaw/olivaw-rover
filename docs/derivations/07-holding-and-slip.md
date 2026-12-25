# 07. Standing on a slope, and wheels that slip

Code: `sim/src/rover_sim/holding.py`, `firmware/rover-core` (`core_tick.rs`, `slip.rs`). Both parts
came out of the MuJoCo model in `olivaw-twin`, which found that the robot rolled away when the link
died on a slope and never noticed spinning wheels. Nothing here was measured on a robot.

## What a stopped robot does on a slope

Released motors (all switches of the bridge open) leave only the dry friction of the gearboxes.
With $m = 2.033$ kg (CAD report), $r = 0.040$ m and a friction of $0.03$ N m at each wheel (a guess,
`[measure]`), the slope that friction holds is

$$\sin\alpha_0 = \frac{4 \cdot 0.03}{r\,m\,g} = \frac{0.12}{0.79776} = 0.15042, \qquad \alpha_0 = 8.65°$$

Steeper than that it rolls away and keeps getting faster.

Shorted motors (both low-side switches closed, zero duty) brake. A motor whose torque falls on a
straight line from $T_s$ at rest to zero at $\omega_0$ makes, when it is shorted, the torque of its own
back-EMF:

$$T = T_s\,\frac{\omega}{\omega_0} = b\,\omega, \qquad b = \frac{0.5884}{13.404} = 0.043897 \ \text{N m s/rad}$$

It takes no energy from the pack, it can only slow a wheel down, and it needs no encoder. But it is a
damper, not a lock: at rest it gives nothing. Beyond $\alpha_0$ the robot creeps at the speed where the
damper carries what friction does not:

$$v = \frac{r}{b}\left(\frac{r\,m\,g\,\sin\alpha}{4} - 0.03\right)$$

| Slope | Released | Shorted |
| --- | --- | --- |
| 5° | stands | stands |
| 10° | rolls away | 4.2 mm/s |
| 15° | rolls away | 19.7 mm/s |
| 20° | rolls away | 34.8 mm/s |
| 30° | rolls away | 63.5 mm/s |

Worked: 15 degrees, $0.79776 \cdot 0.25882 / 4 = 0.051619$ N m of weight per wheel, less 0.03 leaves
0.021619, over $b$ is 0.49249 rad/s, times $r$ is 19.70 mm/s. With no friction at all it would be 47.0 mm/s.

So the firmware shorts the motors whenever it has stopped, for whatever reason, with two exceptions:

- **After an over-current** it opens the bridges. A motor wire that touches the battery's plus is a
  short circuit through a closed low-side switch, and the current sense of the BTS7960 only sees
  its high-side switch, so nobody would notice. The robot can then roll.
- **From power-on to the first command** the bridges stay off: that is what lets a hand turn the
  wheels in the bring-up, and what the pull-down does while the chip is in reset anyway.

While the link is alive and the stick is at zero, the speed loop also works against the creep: as
soon as a wheel moves, it drives. That needs a living link and working encoders, so it is a help and
not the rule.

## Wheels that turn without moving the robot

The gyro does not care about the floor. The wheels claim the yaw rate of page 01 with the geometric
track, $\omega_w = (v_R - v_L)/B$. A skid-steer robot really turns at $\omega_w/\chi$. For four point
contacts and a centred mass $\chi$ follows from the moments about the middle. In a steady turn on the
spot a tyre slides forward at $u - \omega B/2$ (rim speed $u$) and sideways at $\omega L/2$. Friction points
against the slide, and the moments of the two parts must cancel:

$$\left(u - \frac{\omega B}{2}\right)\frac{B}{2} = \frac{\omega L}{2}\cdot\frac{L}{2} \quad\Rightarrow\quad
\chi = \frac{2u}{\omega B} = 1 + \left(\frac{L}{B}\right)^2 = 1 + \left(\frac{144}{188}\right)^2 = 1.5867$$

Neither the weight nor the grip is in it. In 25 simulated robots with their masses, tyres and floors drawn
at random $\chi$ lay between 1.18 and 1.69. A robot that turns at all therefore turns at a rate between
$\omega_w/\chi_\text{max}$ and $\omega_w$, with $\chi_\text{max} = 2$ to be safe. The distance of the gyro (its bias
removed by the filter of page 02) from that band is the **yaw gap**:

$$\gamma = \max\left(0,\ \text{lo} - \omega,\ \omega - \text{hi}\right), \qquad [\text{lo}, \text{hi}] = \text{the interval between } \omega_w/\chi_\text{max} \text{ and } \omega_w$$

More than 0.3 rad/s without a break while the faster rim rolls 450 mm, with a side asked for more than
80 mm/s, is a fault: the robot stops, and with it the odometry that was running on.

Worked: wedged between two chairs, wheels at -200 and +200 mm/s, gyro at zero. $\omega_w = 0.4/0.188 = 2.1277$
rad/s, the band is 1.0638 to 2.1277, so $\gamma = 1.0638$ rad/s, and 450 mm take 2.25 s. Wheels straight at
300 mm/s and a gyro of 0.5 rad/s, because one corner has caught on a door post: $\gamma = 0.5$ rad/s, 1.5 s.

### Why a distance and not a time

An honest robot also leaves the band. While it climbs onto a ramp in a curve, only some of its wheels carry
it, and it runs straight on until the rear axle is up. That is a matter of geometry, so it takes a certain
way of the rims and not a certain time: slower is longer. The first version of this rule waited 0.6 s, and
17 % of 700 simulated curves over the edge of a ramp, over steps and over rough floor were false alarms.

Simulated with the rule switched off, 2180 runs of normal driving with masses, tyres, grip, motors, battery
and gyro drawn at random (flat floor, 8 and 10 degree ramps, steps of 5 and 10 mm, 5 mm rough floor):

| Longest way of the rims with a gap over 0.3 rad/s | |
| --- | --- |
| Flat floor, any curve, spin or reversal | 29 mm |
| Curves over the edge of a ramp, a 5 mm step or rough floor | 330 mm |
| The limit | **450 mm** |
| Six curves against a 10 mm step, 512 to 1632 mm | stuck indeed: they moved a fifth of what the wheels claimed, or less |

The margin is a factor of 1.36 in a simulation, and the simulation knows only the floors it was given.

It also leans on an older rule. In a slow and tight curve over an edge the front and rear wheel of a side
run apart, and the encoder fault (150 mm/s for 1 s) stops the robot: in 95 of the 700 curves over edges
and rough floor, before this page existed. With that rule off, such crossings had gaps of up to 468 mm in
runs that still made 70 % of their way. So whoever loosens the encoder rule must raise `slip_mm` with it.
If the real robot stops with this fault in honest driving, `slip_mm` goes up too.

## What this cannot see

**A robot that slides and turns only for a moment.** One side on ice on a 12 degree ramp left the band for
200 mm of rim travel, less than an honest ramp's edge, so no limit can tell the two apart.

**All four wheels spinning straight ahead**: against a wall, or on a ramp that is too steep. The
wheels claim no turn and the gyro sees none. The motor current does not help either. Wheels that spin
against a wall pull with $\mu m g$, a robot that climbs pulls with $m g \sin\alpha$. On a floor with
$\mu = 0.3$ the wall takes the same current as an honest climb of 17.5 degrees on a better floor, and the
robot does not know its floor. On this board it is worse: the ADC cannot tell anything under about 0.85 A
per side, and the simulated robot against the wall draws 0.86 A. The odometry then runs on until somebody
notices. The accelerometer in the same chip could see it (the wheels claim a speed that no push of the
robot ever gave it), but the firmware does not read it yet.
