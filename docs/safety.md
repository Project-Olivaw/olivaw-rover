# Safety contract

What the robot must do whatever the application above it does. Each line is a test in
`firmware/rover-core/tests/` that runs on the host against a simulated plant. **None has
been tried on hardware**: [04](04-encoder-and-motor-bring-up.md), step 5, repeats them on the robot,
with the wheels off the ground.

The robot weighs about 2 kg and tops out near 0.5 m/s. The hazards are a runaway into furniture or
off a table, a stalled motor heating up, and a LiPo pack taken too low.

**Two ways of standing still.** *Held*: the bridges are on with zero duty, which shorts the motors; they
brake with their own back-EMF, without the pack and without the encoders. *Released*: the bridges are
off and the wheels turn freely. The robot is held whenever it stops, whatever stopped it, except where
the table says released.

| Rule | Why | Test |
| --- | --- | --- |
| After reset the drivers are released (enable low, 10 kOhm pull-down holds it there before the firmware runs) and stay released until the first command arrives | A reset in the middle of a drive must not continue it | `boots_released_and_stays_released_without_a_command`, `before_the_first_command_the_wheels_turn_by_hand` |
| No command for 500 ms: the speed target ramps to zero, then the robot is held | A crashed phone or a lost network stops the robot, on a slope too | `the_watchdog_stops_the_robot_500_ms_after_the_last_command`, `once_it_has_driven_a_stopped_robot_is_held` |
| A dropped Bluetooth link stops at once, without waiting for the watchdog | The link is known to be gone | `a_lost_link_does_not_wait_for_the_watchdog` |
| Emergency stop brakes immediately (both motor terminals to ground) and latches until Clear | One command that always wins | `the_emergency_stop_brakes_at_once_and_latches` |
| A side commanded above 80 mm/s that stays under 15 mm/s for 0.6 s: held, fault latched | A stalled JGA25 draws its stall current for as long as it is asked. A shorted motor that stands draws nothing | `a_stalled_side_stops_the_robot_until_clear`, `a_slow_start_is_not_a_stall` |
| More than 4 A on a side for 0.2 s: **released**, latched, also when another fault holds the robot | Shorts and jams the stall rule is too slow for. A motor wire on the battery's plus would be a short circuit through a closed low-side switch, which the current sense does not see | `over_current_releases_the_motors_until_clear`, `an_over_current_opens_the_bridges_even_when_another_fault_holds_them` |
| The two wheels of a side differ by more than 150 mm/s for 1 s: held, latched | A dead encoder or a wheel loose on its shaft makes the odometry a lie | `a_dead_encoder_is_noticed` |
| A side that moves against its command: held, latched | An encoder wired backwards turns the speed loop into positive feedback. Found by a test, before any hardware | `an_encoder_wired_backwards_cannot_run_away` |
| The gyro is more than 0.3 rad/s away from every turn the wheels can mean while the rims roll 450 mm: held, latched | Wheels that turn without the robot make the odometry a lie, and dig into whatever holds it | `wheels_that_turn_a_wedged_robot_stop_until_clear`, `a_corner_caught_on_a_post_is_seen`, `an_honest_turn_and_the_edge_of_a_ramp_are_not_slip` |
| A side that runs out of voltage slows both sides by the same share | On a low pack a curve must not become a straight line | `a_low_battery_slows_the_curve_and_does_not_open_it` |
| No gyro: odometry continues on encoders, speed capped at 30 percent, fault bit set (not latched) | The robot can crawl home and says its heading is poor | `without_a_gyro_the_robot_crawls_and_says_so` |
| The speed cap command limits every later command | The operator's limit holds | `the_speed_cap_command_limits_speed` |
| Motor pack critical (under 9.9 V for 2 s): no driving until it recovers; held | Protect the pack | `a_critical_battery_stops_driving_and_recovers_by_itself` |
| Duty never exceeds full scale and never jumps at a start (60 per-mille per tick) | Gearboxes and the supply rail | `duty_never_exceeds_full_scale_and_never_jumps_at_start` |

The tests are in `tests/safety.rs`, `tests/holding.rs` and `tests/slip.rs`.

## What "held" is worth on a slope

A shorted motor is a damper and not a lock. The friction of the gearboxes holds the robot on up to
about 8.7 degrees; steeper than that it creeps. Simulated in `olivaw-twin` with the firmware itself,
the commands cut while it drives up; the way down in 2.8 s after it should stand, ten runs each:

| Slope | Released, as it was before | Held |
| --- | --- | --- |
| 5° | stands | stands |
| 10° | 339 to 361 mm, 0.2 m/s | 12 mm, 4 mm/s |
| 15° | 1.5 m, off the ramp | 55 mm, 19 mm/s |
| 20° | 2.0 m, off the ramp | 97 mm, 33 mm/s |

The friction (0.03 N m a wheel) is a guess and the motor's line is the seller's, so all of these are
`[measure]` ([04](04-encoder-and-motor-bring-up.md), step 6). With a third of the friction and a weaker
motor (0.35 N m, 150 rpm) it would be 75 mm/s on 15 degrees. **Do not leave the robot alone on a slope.**
[Derivation 07](derivations/07-holding-and-slip.md) has the numbers by hand.

A held robot resists a push. To move it by hand, switch the motor pack off or press reset.

## What the contract does not cover

- **A slope after a reset or an over-current.** The bridges are off then, and steeper than about 8.7
  degrees the robot rolls away.
- **Wheels that spin straight ahead**, all four alike: against a wall, or on a ramp too steep for the
  tyres. Neither the gyro nor the current can tell it from driving, and the odometry runs on. The same
  goes for one side on ice, where the slide is as short as an honest ramp's edge.
- **Going over its nose.** A fault that holds stops as hard as the emergency stop. Simulated from full
  speed on tyres with a grip of 1.3, the robot as drawn stays on its wheels, on the flat and down 12
  degrees. With the centre of mass 24 mm further forward the emergency stop tips it on that slope; if it
  is 31 mm higher as well, an encoder fault or a dead link does too. Mind what you load on it.

- **Obstacles.** The firmware does not look at the lidar before driving. Whoever sends commands is
  responsible. An automatic stop on a near obstacle belongs to the navigation step.
- **The compute pack.** The ESP32 measures it and raises a fault bit when it is low, but cannot
  switch the Jetson off. Use a cell alarm on that pack.
- **Edges.** No cliff sensor. Do not test on a table.
- **A hung microcontroller.** The enable line stays where the last code left it. The hardware
  watchdog of the chip is not configured yet; that is the first addition after bring-up.
- **Current-sense accuracy.** The over-current threshold depends on a sense ratio that varies by a
  factor of four between chips. The fuse is the real protection.

## Latched faults

Stall, over-current, encoder and slip faults stop the robot and stay until the Clear opcode (`0x02`),
which is the same opcode that clears the emergency stop. Over-current releases the motors, the others
hold them. A fault that returns immediately after
Clear is a real fault.
