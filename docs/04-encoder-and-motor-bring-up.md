# 04. Encoder and motor bring-up

Written before the hardware exists. Wheels **off the ground** for the whole page: put the chassis on
a box. Keep the serial console open (`cargo run --release` leaves it open).

The firmware starts with the drivers released and treats a wheel that turns the wrong way as a
fault, so a wiring mistake here ends in stopped motors, not in a runaway. After the first command a
robot that stands holds its wheels (the motors are shorted): to turn them by hand again, press reset.
The fault is
tested on the host (`an_encoder_wired_backwards_cannot_run_away`) and on nothing else.

## 1. Encoders by hand

Turn each wheel **forward** (the way it rolls when the robot drives forward) at a steady pace. Once
a second, while any wheel turns, the console prints

```text
wheels fl rl fr rr [0, 0, 137, 0] mm/s
```

| See | Means | Do |
| --- | --- | --- |
| The right position shows a positive number | That encoder is wired and counts forward | Nothing |
| A negative number | A and B are swapped, or it is a right-hand motor (mirrored) | Set that wheel's entry in `ENCODER_SIGN` (`firmware/rover-fw/src/config.rs`) to `-1`, or swap the two signal wires |
| A different position shows the number | Two encoder plugs are swapped | Swap them |
| Nothing | No supply, or a signal wire is open | 3.3 V between the encoder's blue and black wires; continuity of yellow and green |
| A number that jumps about with a steady hand | One of the two channels is missing | Check both signal wires |

Expect to flip both right-hand wheels: the motors are identical and the right ones are turned
around.

**Counts per turn.** Mark a tyre, turn the wheel exactly ten times, and compare the distance in the
odometry frame with ten circumferences (2.513 m for an 80 mm wheel). More than a few percent off
means the gear ratio or the pulse count is not what the seller says: correct `[motor]` in
`hardware/params.toml`.

## 2. Gyro sign

Turn the whole chassis by hand, counter-clockwise seen from above. The yaw rate in the odometry
frame must be positive. If it is negative the IMU is mounted the other way up: set `GYRO_Z_SIGN`
to `-1.0`.

## 3. One side under power

Motor switch on. In the app set the speed cap ("max duty") to 300 and push the stick a little
forward.

| See | Means | Do |
| --- | --- | --- |
| Both wheels of each side turn forward, speeds near the command | Good | Go on |
| A side turns backward, then `control: faults ... 0x04` and the motors stop | That side's motor leads are swapped at the driver (the encoder says "backwards") | Swap M+ and M- of that driver, send Clear from the app |
| One wheel of a side turns backward against the other | That one motor is wired in reverse on the shared driver | Swap that motor's two leads |
| A side does not move, then fault `0x01` | Stall detection: no motion for 0.6 s under command | Driver power, enable line (GPIO23), PWM wires |
| Fault `0x02` | Over-current: more than 4 A on a side for 0.2 s | A blocked wheel or a short; also check the sense resistor of [02](02-power-and-wiring.md) |
| Fault `0x04` with all wheels turning forward | Front and rear wheel of a side differ by more than 150 mm/s for a second | A loose wheel on its shaft, or one dead encoder |

Fault bits: 1 stall, 2 over-current, 4 encoder, 8 IMU, 16 compute battery low, 32 slip (the gyro
contradicts the wheels: expected if you command a turn with the wheels in the air). The first three and
slip latch until Clear.

## 4. Step test: the motor's real numbers

The PI gains were computed from the seller's no-load speed and a guessed time constant. Measure
both:

1. Record `olivaw/rover-01/health` (1 Hz) or watch the `wheels` line while commanding 1000 with the
   wheels in the air. The steady speed in mm/s gives the no-load speed: `rpm = speed / 4.19`.
   Put it in `motor.no_load_rpm`.
2. The time constant needs a faster log than 1 Hz: record `olivaw/rover-01/odom_raw` (10 Hz, counts)
   during a step from rest on the floor and find the time to 63 percent of the final speed. Put it
   in `motor.time_constant_s`.
3. `cd sim && uv run rover codegen && uv run rover pi`, then rebuild and flash. The gains follow.

Roadmap criterion: at a steady command the wheel speed stays within 5 percent of the target. In
simulation the loop does that on a motor 20 percent weaker than modelled.

## 5. Watchdog and emergency stop, for real

| Do | Expect |
| --- | --- |
| Drive, then switch Bluetooth off on the phone | The wheels ramp to zero at once (link lost) and then resist a turn by hand |
| Drive from the hub's API only, then stop sending | Stop within 0.5 s plus the ramp |
| Press the emergency stop while driving | The wheels brake (both motor terminals shorted), and no command moves them until Clear |
| Hold both wheels of one side while driving slowly | Fault `0x01` (stall) within about a second, all motors stop |
| Hold one wheel only | Fault `0x04` (the two wheels of a side disagree) after about a second |

| Command a turn at 400 with the wheels in the air | Fault `0x20` (slip) after two to three seconds: the wheels claim a turn and the gyro sees none |

These are the tests of `firmware/rover-core/tests/`, repeated on hardware. Do not skip them
because the host tests pass.

## 6. On a board: does it hold?

The simulation rests on a guessed friction and the seller's motor. A board, some books and a phone's
level replace both:

1. Press reset, so that the motors are released. Tilt the board until the robot starts to roll. That
   angle is the friction ([derivation 07](derivations/07-holding-and-slip.md) expects 8.7 degrees). Catch it.
2. Set the board to 15 degrees. Drive up a little, switch the phone's Bluetooth off, and time the creep
   over 100 mm. Expected: about 19 mm/s, so 5 s. Much faster means the motors brake less than the
   seller's line says, and the table in [safety.md](safety.md) must change.
3. Drive curves over a door sill, a carpet's edge and the foot of the board. Fault `0x20` there is a
   false alarm: raise `control.slip_mm`. Fault `0x04` there means the front and rear wheel of a side
   really ran apart: look at `control.encoder_mismatch_mm_s`.
