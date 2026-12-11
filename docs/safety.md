# Safety contract

What the robot must do whatever the application above it does. Each line is a test in
`firmware/rover-core/tests/safety.rs` that runs on the host against a simulated plant. **None has
been tried on hardware**: [04](04-encoder-and-motor-bring-up.md), step 5, repeats them on the robot,
with the wheels off the ground.

The robot weighs about 2 kg and tops out near 0.5 m/s. The hazards are a runaway into furniture or
off a table, a stalled motor heating up, and a LiPo pack taken too low.

| Rule | Why | Test |
| --- | --- | --- |
| After reset the drivers are released (enable low, 10 kOhm pull-down holds it there before the firmware runs) and stay released until a command arrives | A reset in the middle of a drive must not continue it | `boots_released_and_stays_released_without_a_command` |
| No command for 500 ms: the speed target ramps to zero, then the drivers are released | A crashed phone or a lost network stops the robot | `the_watchdog_stops_the_robot_500_ms_after_the_last_command` |
| A dropped Bluetooth link stops at once, without waiting for the watchdog | The link is known to be gone | `a_lost_link_does_not_wait_for_the_watchdog` |
| Emergency stop brakes immediately (both motor terminals to ground) and latches until Clear | One command that always wins | `the_emergency_stop_brakes_at_once_and_latches` |
| A side commanded above 80 mm/s that stays under 15 mm/s for 0.6 s: all motors released, fault latched | A stalled JGA25 draws its stall current for as long as it is asked | `a_stalled_side_releases_the_motors_until_clear`, `a_slow_start_is_not_a_stall` |
| More than 4 A on a side for 0.2 s: released, latched | Shorts and jams the stall rule is too slow for | `over_current_releases_the_motors_until_clear` |
| The two wheels of a side differ by more than 150 mm/s for 1 s: released, latched | A dead encoder or a wheel loose on its shaft makes the odometry a lie | `a_dead_encoder_is_noticed` |
| A side that moves against its command: released, latched | An encoder wired backwards turns the speed loop into positive feedback. Found by a test, before any hardware | `an_encoder_wired_backwards_cannot_run_away` |
| No gyro: odometry continues on encoders, speed capped at 30 percent, fault bit set (not latched) | The robot can crawl home and says its heading is poor | `without_a_gyro_the_robot_crawls_and_says_so` |
| The speed cap command limits every later command | The operator's limit holds | `the_speed_cap_command_limits_speed` |
| Motor pack critical (under 9.9 V for 2 s): no driving until it recovers | Protect the pack | `a_critical_battery_stops_driving_and_recovers_by_itself` |
| Duty never exceeds full scale and never jumps at a start (60 per-mille per tick) | Gearboxes and the supply rail | `duty_never_exceeds_full_scale_and_never_jumps_at_start` |

## What the contract does not cover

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

Stall, over-current and encoder faults release the motors and stay until the Clear opcode (`0x02`),
which is the same opcode that clears the emergency stop. A fault that returns immediately after
Clear is a real fault.
