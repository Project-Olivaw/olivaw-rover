# 08. Troubleshooting

Problems expected from the design, with the reasoning. None was met on hardware yet; when one is,
replace the guess with what was found.

## It does not link or boot

| Symptom | Likely cause | Do |
| --- | --- | --- |
| `undefined reference to ld_iscan_evt_start_cbk` | `firmware/rover-fw/ld/rom-bt-esp32.x` is not being passed to the linker | It is added by `build.rs`; run `cargo clean` in `firmware/rover-fw` and rebuild |
| Boots, then panics when Bluetooth starts | The three ROM addresses in that file, or this radio crate version, do not suit the chip revision | Fallback: move `rover-fw` and `rover-board` to the car's crate set (esp-hal 1.1.2, esp-radio 1.0.0-beta.0, trouble-host 0.6), which links without the file and is the set the car was built on. The BLE and Wi-Fi tasks then need the older API: the car's `olivaw-car/src/tasks/` is the reference |
| No console output at all, in one position of the rear right wheel | GPIO15 held low at reset silences the boot log | Harmless; the firmware's own log lines still appear after boot. If they do not, it is something else |
| Cannot flash: "wrong boot mode" | Something pulls GPIO2 up or GPIO0 is not reaching ground | Nothing external belongs on GPIO2; hold BOOT while flashing starts |
| Resets when the motors start | Supply dip on the motor rail | The 1000 uF capacitor; MP1584EN set to 5.0 V, not lower; thicker wires to the drivers |

## It boots and will not drive

| Symptom | Likely cause | Do |
| --- | --- | --- |
| Motors stop, `faults=0x04` right after the first command | An encoder counts backwards | [04](04-encoder-and-motor-bring-up.md), step 1 |
| `faults=0x01` on the floor but not in the air | Stall thresholds too tight for this floor, or the deadband is larger than assumed | Raise the command; then measure `motor.deadband_permille` and the stall thresholds in `[control]` |
| `faults=0x02` when starting | Current-sense scale wrong (10 kOhm on the board and no 1.1 kOhm added: the ADC saturates) | [02](02-power-and-wiring.md), "Current sense" |
| `faults=0x20` while it is stuck | The wheels turned and the gyro saw no such turn | Free it, then Clear |
| `faults=0x20` or `0x04` in a curve over a sill or a ramp's edge | Only some wheels carry the robot there and it does not follow them. Seen in simulation, mostly in slow and tight curves | Cross edges straight; then [04](04-encoder-and-motor-bring-up.md), step 6 |
| The wheels are hard to turn by hand | Expected once it has driven: a robot that stands holds its motors shorted | Press reset, or switch the motor pack off |
| Crawls at 30 percent, `faults=0x08` | The IMU did not answer | Wiring of SDA 21 and SCL 22, 3.3 V, the address (AD0 low is 0x68) |
| Drives, then stops and will not restart, battery flag | Motor pack under 9.9 V for two seconds | Charge. It recovers by itself above 10.2 V |
| Wheels hum and do not turn at low commands | Below the deadband | Expected under about 8 percent duty; the PI's integral gets it moving within a fraction of a second |
| Speed oscillates | The real motor is faster than modelled (gain too high) or the time constant is far off | [04](04-encoder-and-motor-bring-up.md), step 4 |

## It drives and the numbers are wrong

| Symptom | Likely cause | Do |
| --- | --- | --- |
| Distance off by a constant factor | Wheel diameter under load, or the gear ratio | [05](05-odometry-calibration.md), straight run |
| Heading turns too little or too much with `flags` showing "fused" | Gyro scale, or the IMU is tilted | Spin calibration; mount the IMU flat |
| Heading drifts while standing | The filter has not seen a rest yet, or the wheels are creeping | Stand still for a second after switching on; check that the wheel speeds read exactly zero |
| Heading is good with the gyro and far off without | Normal for skid steer | That is the result of [06](06-the-square-test.md) |
| Map walls doubled after a turn | Deskew sign or timing | Compare with `DESKEW_SCANS = false`. If deskew makes it worse, the lidar's first point is not where the sweep starts ([derivation 05](derivations/05-scan-deskew.md), assumptions) or the lidar is mounted rotated |
| The Jetson browns out when the camera starts | Converter or cable drop | Measure at the 40-pin header under load; shorten and thicken the 5 V lead |

## Checks that need no robot

```sh
scripts/verify.sh
```

A failure there is a software or design problem and is cheaper than any row above.
