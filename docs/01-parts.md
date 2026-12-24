# 01. Parts

The list is [`hardware/bom.md`](../hardware/bom.md): owned, in transit, to buy, to print, fasteners,
and the power budget of both rails. This page is what to do when the parts are on the table.

## Buy before anything else

The Jetson is not owned. The plan is a Jetson Orin Nano Super (2027-Q1); its hole pattern and power
input are not the Nano's that the CAD and the power budget were drawn for `[measure]`, so check
both before buying anything for it.

For a Jetson Nano, one part decides whether it runs at all: a **5 V converter rated 5 A or more**.
The five MP1584EN modules owned are good for about 2 A continuous, and the Jetson's barrel jack
wants up to 4 A. The design uses a Pololu D24V90F5 (5 V, 9 A). The rest of the to-buy list is small
parts: switches, fuses, a capacitor, resistors, straps, M3 screws and inserts, and standoffs for
the two drivers.

## Measure when it arrives

The CAD and the firmware were built on numbers from seller pages. Each of these is marked
`[measure]` in `hardware/params.toml`. Measure, correct the file, then run `scripts/verify.sh`: the
CAD checks, the firmware constants and the simulator all follow.

| Part | Measure | Parameter | Why it matters |
| --- | --- | --- | --- |
| Motor | Shaft diameter, across the flat, length from the gearbox face | `motor.shaft_*` | The wheel hub. Print `fit_shaft` first |
| Motor | Hole spacing and boss diameter on the gearbox face | `motor.face_hole_spacing_mm`, `motor.boss_*` | The mount. Print `fit_face` first |
| Motor | Gearbox, can and encoder lengths, diameters | `motor.gearbox_*`, `motor.can_*`, `motor.encoder_length_mm` | Two motors face each other under the deck with 26 mm between them |
| Motor | Counts per wheel turn: turn the wheel ten times by hand, read the count | `motor.gear_ratio`, `motor.encoder_ppr_motor` | Metres per count. The calibration corrects a small error, not a wrong gear ratio |
| Motor | No-load speed at 12 V, stall current | `motor.no_load_rpm`, `motor.stall_current_a` | PI gains, fuse and fault thresholds |
| BTS7960 | Board size, hole pattern, the marking of the resistor at the IS pins (103 or 102) | `cad.size.bts7960_*`, `power.sense.bts7960_is_resistor_ohm` | Bosses on the deck; the current-sense scale |
| BTS7960 | Whether the logic works with VCC at 3.3 V | none | See [02](02-power-and-wiring.md): the alternative is a level shifter |
| Batteries | Length, width, height with the wires | `cad.battery_bay_mm`, `cad.size.battery_mm` | The bays are 110 x 36 mm |
| Jetson | Carrier revision, hole pattern, height with heat sink, J48 jumper present | `cad.size.jetson_*` | Standoffs on the upper deck; 7 mm under the lidar platform |
| Astra Pro | Body without the foot | `camera.size_mm` | The cradle and the lidar's view over it |
| Lidar | Nothing: the data sheet has drawings | | |
| Switches | Panel hole and depth | `cad.size.switch_*` | The two tabs at the back |
| MP1584EN | Output voltage, set to 5.0 V before connecting anything | none | It arrives set to anything |
| Screw kits | Whether there are M2.5 x 6 and M2.5 x 8 | none | Lidar and Jetson |

## Print order

1. `fit_shaft` and `fit_face`. Correct the parameters until both fit.
2. One `motor_mount`, one `wheel`, one `tyre`: build one drive unit (manual, part A) and run it on
   the bench ([04](04-encoder-and-motor-bring-up.md)).
3. The other three drive units and the `chassis`: the lower deck is a complete robot without
   sensors, enough for [05](05-odometry-calibration.md).
4. `deck_post` x 4, `deck_upper`, `lidar_tower`, `astra_base`, `astra_cradle`.

Ready OrcaSlicer files, with the settings inside and in this order:
[`hardware/print/PRINT.md`](../hardware/print/PRINT.md). Estimated print mass and the size of each part are in
[`hardware/cad/CAD_REPORT.md`](../hardware/cad/CAD_REPORT.md). The print settings are a starting
point: nothing was printed.
