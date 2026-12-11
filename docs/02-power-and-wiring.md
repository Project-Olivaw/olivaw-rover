# 02. Power and wiring

A plan, not a record: nothing here was wired. The diagrams are generated from
`hardware/params.toml` by `hardware/schematics/gen_wiring.py`, and the pin choices are checked by
`hardware/schematics/pinmap.py` ([pin map](../hardware/schematics/pin-map.md)).

![Power](../hardware/schematics/01-power.png)

## Two rails

| Rail | Pack | Feeds | Fuse |
| --- | --- | --- | --- |
| Motor | Left 3S 2200 mAh | Both BTS7960, and through one MP1584EN (5 V) the ESP32 and the lidar | 10 A |
| Compute | Right 3S 2200 mAh | The 5 V 9 A converter, the Jetson, and through its USB the camera | 5 A |

The two pack negatives are joined at one point, because the ESP32 measures both pack voltages. No
positive wire crosses from one rail to the other. Budget per rail: [`hardware/bom.md`](../hardware/bom.md).

## Build it in stages, measuring each

Use a current-limited bench supply at 12 V and 1 A instead of a pack until stage 5, if there is one.

| Stage | Connect | Measure before going on |
| --- | --- | --- |
| 1 | MP1584EN alone to 12 V | Turn its trimmer until the output is 5.0 V. Mark it |
| 2 | MP1584EN to the ESP32's VIN and GND | 3.3 V on the 3V3 pin; the board boots (`rover-fw ... starting`). **Never USB and VIN together** unless the board has a diode between them `[measure]`: unplug the 5 V wire when flashing, as on the car |
| 3 | The two dividers (100 kOhm on top, 22 kOhm to ground) | At 12.6 V the tap reads 2.27 V. It must stay under 3.3 V at any pack voltage |
| 4 | IMU: 3V3, GND, SDA 21, SCL 22 | The console prints `imu: MPU6500 at 0x68` (or the name of the chip found) |
| 5 | One BTS7960: B+ and B- to the motor rail, VCC to 3V3, GND, R_EN and L_EN together to GPIO23 with 10 kOhm to ground, RPWM and LPWM | With the firmware idle, R_EN reads 0 V and the motor terminals are dead |
| 6 | One motor to M+ and M-, its encoder to 3V3, GND and two inputs | [04](04-encoder-and-motor-bring-up.md) |
| 7 | The second driver, the other motors, the lidar (red 5 V, black GND, yellow to GPIO27, green to GPIO25) | The lidar spins when scanning is switched on from the app |
| 8 | Compute rail: fuse, switch, converter, barrel plug, **Jetson not plugged in** | 5.0 to 5.2 V at the plug, centre positive |
| 9 | J48 jumper on, Jetson plugged in | It boots; the voltage at the 40-pin header's 5 V pin stays above 4.75 V with the camera streaming |

![Signals](../hardware/schematics/02-signals.png)

## The decisions that need a measurement

**BTS7960 logic at 3.3 V.** The module has a 74HC244 buffer between its header and the driver chips.
Powered from 5 V, that buffer wants 3.15 V for a logic high, which a 3.3 V ESP32 pin meets with no
margin. Powered from 3.3 V it wants 2.3 V, and its 3.3 V output is still above the 2.15 V the
driver chips need. So the plan is VCC = 3.3 V. This rests on the module's VCC pin feeding only the
buffer, which the documents found do not confirm. Check with a multimeter that VCC is not connected
to B+ before applying power. If the drivers do not switch cleanly at 3.3 V, use VCC = 5 V and a
level shifter on the five signals.

**Current sense.** Each driver chip sources a current proportional to the motor current (1/8500,
typical) out of its IS pin. The module puts a resistor from IS to ground: 10 kOhm on boards people
have measured, 1 kOhm on the schematic that circulates. With 10 kOhm, 3 A would give 3.5 V: too
much for the ESP32. The firmware assumes 1 kOhm in total (0.35 V at 3 A, read at the ADC's most
sensitive range), so:

- read the marking next to the IS pins;
- if it is `103`, add 1.1 kOhm from each IS pin to ground;
- join R_IS and L_IS of one module and take them through 10 kOhm to the ADC pin, so a fault on the
  module cannot push current into the ESP32.

The ratio varies from 3000 to 14000 between chips. The current reading is good for "stalled or
not", not for measuring power.

**Encoders at 3.3 V.** The Hall boards run from 3.3 to 5 V. They are powered from 3.3 V so their
outputs never exceed what the ESP32 tolerates.

**Capacitor.** 1000 uF, 25 V, across the motor rail at the drivers, short leads. The MP1584EN
shares that rail with four motors; this is what keeps the ESP32 alive when they start.

## Pins

Generated table: [`hardware/schematics/pin-map.md`](../hardware/schematics/pin-map.md). The motor
inputs, the lidar and the battery divider are on the car's pins; the encoders took the free ones.
