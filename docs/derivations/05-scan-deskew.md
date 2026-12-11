# 05. Scan deskew

Code: `sim/src/rover_sim/deskew.py`, `firmware/rover-deskew`, used by the lidar task of `rover-fw`.

## The problem

The RPLIDAR C1 takes 0.1 s to sweep a full circle. At 0.5 m/s the robot moves 5 cm during one sweep,
and at 1 rad/s it turns 5.7 degrees. The points of one scan were measured from different places, but
the scan matcher treats them as measured from one. Walls come out bent or doubled. The car had no
way to fix this. The rover knows its twist $(v, \omega)$ from page 02.

## The correction

Every point is moved into the frame the robot has at the **end** of the sweep.

The lidar reports an angle $\alpha$ clockwise from the robot's x axis and a distance $r$. The first
point of a frame has angle $\alpha_0$ and the beam turns clockwise at a constant rate, so a point at
angle $\alpha$ was measured after the fraction $f = ((\alpha - \alpha_0) \bmod 360°)/360°$ of the
sweep. Its age at the end of the sweep is

$$t = P\,(1 - f)$$

with $P$ the rotation period (measured from the frame timestamps, 0.1 s nominal). In the frame the
robot had at that moment, the point is at

$$\mathbf{p} = r\,(\cos\varphi, \sin\varphi), \qquad \varphi = -\alpha$$

In the time $t$ the robot moved on an arc with constant twist: it turned $\Delta\theta = \omega t$
and its origin moved to $\mathbf{d} = v t\,(\cos\tfrac{\Delta\theta}{2}, \sin\tfrac{\Delta\theta}{2})$
in the old frame (the midpoint rule of page 01). The same point, seen from the new frame:

$$\mathbf{p}' = R(-\Delta\theta)\,(\mathbf{p} - \mathbf{d})$$

and it goes back to the wire format as $\alpha' = -\operatorname{atan2}(p'_y, p'_x)$,
$r' = \|\mathbf{p}'\|$. A point with distance zero (no return) is left alone.

After the correction the angles are no longer in increasing order near the seam of the sweep, so the
firmware sorts the points by angle before publishing: the scan format promises increasing angles.

## Worked numbers

Wire units: angle in 1/64 degree, distance in 1/4 mm. $P = 0.1$ s, $\alpha_0 = 0$.

1. Straight ahead, first point of the sweep: $\alpha = 0$, 8000 units (2 m), $v = 0.5$ m/s. Age
   0.1 s, the robot came 0.05 m closer: 1.95 m, so $(0, 7800)$.
2. To the right: $\alpha = 5760$ (90 degrees), 4000 units (1 m), $v = 0.5$ m/s. Age 0.075 s,
   $\mathbf{p} = (0, -1)$, $\mathbf{d} = (0.0375, 0)$, $\mathbf{p}' = (-0.0375, -1)$: distance
   1.000703 m, angle $90° + 2.1476° = 92.1476°$, so $(5897, 4003)$.
3. Behind, while turning left at 1 rad/s: $\alpha = 11520$ (180 degrees), age 0.05 s,
   $\Delta\theta = 0.05$ rad = 2.865 degrees. The robot turned left, so the point moved clockwise
   in its frame: $\alpha' = 11520 + 183 = 11703$, distance unchanged.

`test_05_deskew_points` and `derivation_05_points` assert these; five more cases, with $\alpha_0$
not zero, are shared through `fixtures/deskew.json`.

## In simulation

A square room scanned while driving at 0.5 m/s and turning at 1.2 rad/s: the walls bend without
the correction and line up again with it: the rms distance from the true walls is above 3 cm raw and
below 4 mm deskewed (`test_deskew_straightens_the_walls`). In that
test the twist is known exactly. On the robot it is the EKF's estimate, which is not exact.

![A room scanned while moving, raw and deskewed, simulation](../images/deskew.png)

## Assumptions to check on the robot

- The twist is constant during one sweep. At 50 Hz control and 10 Hz scans that is five control
  ticks; under hard acceleration it is wrong by a few millimetres.
- **The first point of a frame is where the sweep starts.** The lidar pump of `olivaw-fw` cuts
  frames at the lidar's start flag; that the flag sits at the angle of the first point is taken from
  the frames the car produced, `[measure]` on the rover.
- The lidar's zero angle points along the robot's x axis, as mounted in the CAD. A mounting offset
  rotates the whole scan and does not disturb the deskew.
- The lidar sits 41 mm ahead of the robot centre. The correction above uses the robot's twist as if
  the lidar were at the centre; in a turn at 1 rad/s that neglects 0.041 m × 0.1 rad = 4 mm at most.
