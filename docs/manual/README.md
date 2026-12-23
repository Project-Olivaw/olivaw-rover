# Olivaw Rover: assembly manual

**Juan Manuel Young Hoyos** · [@Youngermaster](https://github.com/Youngermaster) · Project Olivaw

[This robot](https://github.com/Project-Olivaw/olivaw-rover) · [Project Olivaw](https://github.com/Project-Olivaw)

PDF version: [olivaw-rover-assembly-manual.pdf](olivaw-rover-assembly-manual.pdf)

<p align="center"><img src="img/hero.png" width="640"></p>

A four-wheel skid-steer rover that measures its own motion (four encoders and a gyro in an EKF) and carries a lidar, a depth camera and a Jetson Nano. Designed and simulated, not built yet: this manual was written from the CAD before the first print. 21 printed parts, 26 inserts, 58 screws; the optional Vector shell adds 48 printed pieces.

## How this manual works

> **Warning.** This robot has **not been built yet**. The manual was written from the CAD, before the first print, to find mistakes on paper. Sizes of bought parts come from seller pages and data sheets. Print the two fit tests first, measure what the list in [`hardware/bom.md`](../../hardware/bom.md) marks `[measure]`, and expect to correct this manual while you build.

Three small builds, then they go together. Do them in this order.

<p align="center"><img src="img/map.png" width="62%"></p>

|  | Build | What you make |
| --- | --- | --- |
| **A** | Drive units | four times: a motor in its mount with a wheel |
| **B** | Lower deck | the chassis on the four drive units, with drivers, ESP32, batteries and switches |
| **C** | Upper deck | Jetson, lidar on its tower, camera on its tilting cradle |
| **D** | Together | upper deck onto the posts, then the wiring |

In every picture the **coloured** parts are the ones you add in that step. **Pale** parts are already there. A blue arrow shows the way a part goes on.

Screws are colour-coded by length in the pictures (real ones are all the same colour):

| Screw | Colour in the pictures |
| --- | --- |
| M3 x 6 | pink |
| M3 x 8 | blue |
| M3 x 12 | green |

Yellow cylinders are heat-set inserts, light grey discs are washers.

> **Green** screws in the pictures are M2.5 (lidar and Jetson). Yellow cylinders are heat-set inserts.

<p align="center"><img src="img/hero-side.png" width="80%"></p>

## Parts

Printed parts, by spool. **White PETG** (the Rapid PETG, still on its way; black PETG prints the same parts): chassis, upper deck and lidar tower. **Black PETG**: posts, motor mounts, camera base and cradle, `fit_face`. **Orange PLA+**: wheels and `fit_shaft`. **Black TPU 95A**: tyres. 0.2 mm layers, 4 walls, 30 % gyroid (tyres: 3 walls, 15 %). No part needs supports in the orientation of the files in [`hardware/cad/stl`](../../hardware/cad/stl) except the **camera cradle**: turn supports on for its two ledges. Every part fits a 200 x 200 mm bed.

| <img src="img/part-chassis.png" width="150"> | <img src="img/part-mount.png" width="150"> | <img src="img/part-post.png" width="150"> | <img src="img/part-upper.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** chassis | **4 x** motor mount | **4 x** deck post | **1 x** upper deck |

| <img src="img/part-tower.png" width="150"> | <img src="img/part-abase.png" width="150"> | <img src="img/part-cradle.png" width="150"> | <img src="img/part-wheel.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** lidar tower | **1 x** camera base | **1 x** camera cradle | **4 x** wheel |

| <img src="img/part-tyre.png" width="150"> |
| :---: |
| **4 x** tyre (TPU) |


Bought parts. The full list, with what is owned and what is still to buy, is in [`hardware/bom.md`](../../hardware/bom.md). The Jetson is not owned yet: the plan is a Jetson Orin Nano Super, whose hole pattern and power input differ from the Nano drawn here `[measure]`.

| <img src="img/part-motor.png" width="150"> | <img src="img/part-bts.png" width="150"> | <img src="img/part-carrier.png" width="150"> | <img src="img/part-battery.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **4 x** JGA25-370 motor | **2 x** BTS7960 driver | **1 x** ESP32 carrier board | **2 x** 3S LiPo 2200 mAh |

| <img src="img/part-buck.png" width="150"> | <img src="img/part-jetson.png" width="150"> | <img src="img/part-lidar.png" width="150"> | <img src="img/part-astra.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** 5 V 9 A converter | **1 x** Jetson Nano | **1 x** RPLIDAR C1 | **1 x** Astra Pro |

| <img src="img/part-switch.png" width="150"> |
| :---: |
| **2 x** power switch |


| Hardware | Count | Where |
| --- | --- | --- |
| M3 x 6 | 8 | motors to their mounts (the gearbox holes are 4.5 mm deep: nothing longer) |
| M3 x 8 | 42 | 8 chassis to mounts, 4 wheel clamps, 8 posts, 4 tower, 2 camera base, 4 cradle, 12 boards |
| M3 nut | 4 | one in each wheel hub |
| M3 heat-set insert, 4.6 x 5.7 mm | 26 | 8 mounts, 8 posts, 4 tower, 2 camera base, 4 cradle |
| M2.5 x 6 | 4 | lidar (its holes are 4 mm deep: nothing longer) |
| M2.5 x 8 | 4 | Jetson into the printed standoffs |
| Hook-and-loop strap, 20 mm | 3 | two batteries, one camera |

Tools: Fanttik T1 Max soldering iron (inserts and wiring) with lead-free Sn99.3Cu0.7 solder, 0.8 mm (it melts at 227 °C: tip at about 350 °C), AstroAI multimeter, VCELINK wire stripper, HiLetgo logic analyser (encoder channels), 2 mm and 2.5 mm hex keys, side cutters, tape measure.

## Fit tests

Two small prints prove the two fits everything hangs on. They take 15 minutes and save a wheel or a mount.

<p align="center"><img src="img/fit.png" width="62%"></p>

| Print | Try | It is right when | If not |
| --- | --- | --- | --- |
| `fit_shaft` (PLA+) | Push it onto a motor shaft, flat to flat. Drop an M3 nut into the slot and turn an M3 x 8 in from the side. | it slides on by hand with no play you can feel, and the screw clamps it | change `d_bore_clearance_mm` in `hardware/params.toml`, run `hardware/cad/cad.sh` |
| `fit_face` (PETG) | Hold it on the gearbox face and put both M3 x 6 in. | the boss sits in the middle hole, both screws start by hand and their heads sink below the surface | measure the hole spacing and the boss; change `face_hole_spacing_mm` or `boss_diameter_mm` |

## Before you build

**Inserts.** 26 of them, all M3. Soldering iron at 230 °C for PETG, press straight, stop flush. Mounts: two from the top. Posts: one in each end. Tower: one in the foot of each leg. Camera base: two from below. Cradle: two in the outer face of each lug.

<p align="center"><img src="img/inserts.png" width="60%"></p>

**Electronics on the bench.** Solder and test the electronics loose on the table before anything is screwed down:

| Do | Guide | You are ready when |
| --- | --- | --- |
| Build the carrier board and the two dividers | [02 Power and wiring](../02-power-and-wiring.md) | the multimeter shows 5.0 V after the small converter and under 3.3 V on both divider taps |
| Flash the firmware | [03 Flash](../03-flash.md) | the console prints `ble: advertising as OLIVAW-ROVER` and no `imu: not found` line |
| Turn each wheel by hand, then run each side | [04 Encoder and motor bring-up](../04-encoder-and-motor-bring-up.md) | all four counts go up when rolling forward and each side follows a speed command |

What turning a wheel by hand does: each motor's Hall encoder gives two channels a quarter of a cycle apart, the ESP32 counts every edge of both, and one count is 0.122 mm of tyre. The logic analyser shows the same two channels.

<p align="center"><img src="img/fig-encoder.png" width="72%"></p>

> **Warning.** LiPo packs. Fuse each pack within 10 cm of its plug, and never leave a pack charging alone. The firmware refuses to drive below 9.9 V on the motor pack; nothing protects the pack from the Jetson, so the health frame's compute-battery warning is the only alarm. Add a cell alarm to each balance plug.

## A  Drive units

Build this four times. The four are identical: the right-hand ones are the same parts turned around.

### A1  Motor into its mount  (x 4)

**You need:** 1 x motor mount, 1 x JGA25-370 motor, 2 x M3 x 6 (pink)

<p align="center"><img src="img/a1.png" width="640"></p>

The gearbox goes between the two pads, shaft through the middle hole, until its face lies flat on the plate. Turn the motor so the encoder cable leaves **towards the pads** (up, when the robot stands). Two M3 x 6 from the outside. Right when: the screw heads are below the surface and the shaft turns as freely as before.

### A2  Tyre onto the wheel  (x 4)

**You need:** 1 x wheel, 1 x tyre (TPU)

<p align="center"><img src="img/a2.png" width="640"></p>

Stretch the TPU band over the rim until it sits between the two lips. The hole in the rim is for the screwdriver of step A3, so do A3 first if the tyre is hard to pull back. Right when: the tyre does not turn on the rim by hand; if it does, a drop of cyanoacrylate under it.

### A3  Wheel onto the shaft  (x 4)

**You need:** 1 x M3 x 8 (blue), 1 x M3 nut

<p align="center"><img src="img/a3.png" width="640"></p>

Slide the nut into the slot of the hub from the open side. Turn the shaft until its flat faces the screw hole, push the wheel on until it stops 1 mm from the mount, and tighten the M3 x 8 through the nut onto the flat. Right when: the wheel does not rub on the mount and cannot be pulled off.

> The shaft sits only about 6 mm deep in the hub `[measure]`. If a wheel works loose in the first hour of driving, that is the first thing to redesign: tell the repository.

## B  Lower deck

### B1  Chassis onto the four drive units

**You need:** 1 x chassis, 8 x M3 x 8 (blue)

<p align="center"><img src="img/b1.png" width="640"></p>

Stand the four units on the table, wheels out. Lower the chassis onto the pads: the two tabs with the big holes are the **back**. Feed each motor cable up through the nearest slot. Two M3 x 8 per mount, from above. Right when: the robot stands on four wheels without rocking, and each wheel turns by hand.

### B2  Drivers and the ESP32 board

**You need:** 2 x BTS7960 driver, 1 x ESP32 carrier board, 12 x M3 x 8 (blue)

<p align="center"><img src="img/b2.png" width="640"></p>

The two BTS7960 modules stand on the bosses at the front and at the back, power terminals towards the nearest end. The carrier board (ESP32, small 5 V converter, IMU) goes in the middle, USB socket towards the back. The screws cut their own thread in the bosses: stop when the board is held, do not strip them. The IMU must lie flat and must not move: the robot measures its turning with it. `[measure]`: a BTS7960 module stands on its heat sink, so its holes are about 30 mm above the bosses and an M3 x 8 cannot reach; use standoffs, decided with the module on the table.

### B3  Four posts

**You need:** 4 x deck post, 4 x M3 x 8 (blue)

<p align="center"><img src="img/b3.png" width="640"></p>

One M3 x 8 from below into each post. Right when: the posts stand straight and do not turn.

### B4  Batteries, converter, switches

**You need:** 2 x 3S LiPo 2200 mAh, 1 x 5 V 9 A converter, 2 x power switch

<p align="center"><img src="img/b4.png" width="640"></p>

Each pack lies on its three rails between the end stops and is held by a strap through the slot beside it: **motor pack on the left, compute pack on the right**, the same sides as their switches in the two tabs at the back. The 5 V 9 A converter sticks to the deck with foam tape, next to the compute pack. Do not plug the packs in yet.

## C  Upper deck

### C1  Jetson onto its standoffs

**You need:** 1 x upper deck, 1 x Jetson Nano, 4 x M2.5 x 8 screw

<p align="center"><img src="img/c1.png" width="640"></p>

The deck's two rails face up. The Jetson sits at the back, its connector edge facing the right side. Four M2.5 x 8 cut their own thread in the printed standoffs. `[measure]`: the hole pattern (86 x 58 mm) is from a forum drawing; check it on your carrier board before printing the deck.

### C2  Lidar onto the tower

**You need:** 1 x lidar tower, 1 x RPLIDAR C1, 4 x M2.5 x 6 screw

<p align="center"><img src="img/c2.png" width="640"></p>

Four M2.5 x 6 from below, through the platform into the lidar. Not longer: the lidar's threads are 4 mm deep. Turn the lidar so its cable leaves towards the back, and lead the cable down between the legs.

### C3  Tower onto the deck

**You need:** 4 x M3 x 8 (blue)

<p align="center"><img src="img/c3.png" width="640"></p>

Four M3 x 8 from below the deck into the feet of the tower. The lidar cable goes down through the slot under the tower.

### C4  Camera base and cradle

**You need:** 1 x camera base, 1 x camera cradle, 6 x M3 x 8 (blue)

<p align="center"><img src="img/c4.png" width="640"></p>

Base: two M3 x 8 from below the deck. Cradle: it hangs between the two ears on four M3 x 8, two per side. The front screw of each side is the pivot, the rear one slides in the curved slot and clamps the tilt: 0, 10 or 20 degrees nose-down. Start at 0.

### C5  Camera onto the cradle

**You need:** 1 x Astra Pro

<p align="center"><img src="img/c5.png" width="640"></p>

The Astra Pro lies between the two lips, lens forwards, and one strap goes through the slot on each side and over the camera. Its own foot comes off first (`[measure]`: the foot's thread is not documented, so the cradle does not use it). Right when: at 20 degrees of tilt the top of the camera is still below the lidar's window.

## D  Together

### D1  Upper deck onto the posts

**You need:** 4 x M3 x 8 (blue)

<p align="center"><img src="img/d1.png" width="640"></p>

Lower the upper deck onto the four posts, camera at the front. Four M3 x 8 from above. Right when: nothing on the lower deck touches the upper one (the drivers come close: 4 mm).

**D2  Wiring.** Follow the two diagrams. Power first, with the packs unplugged, then the signals. The full procedure with what to measure at each stage is in [02 Power and wiring](../02-power-and-wiring.md).

Power: two packs, two rails, one ground. The picture shows one rail of each kind on the bench; the small converter for the ESP32 and the lidar, the dividers and the other three motors are in the full diagram, [`hardware/schematics/01-power.png`](../../hardware/schematics/01-power.png).

<p align="center"><img src="img/fig-power.png" width="95%"></p>

<p align="center"><img src="img/wiring-signals.png" width="95%"></p>

> **Warning.** Before the first pack goes in: both switches off, the multimeter on continuity between the two terminals of each XT60 lead (it must **not** beep), and the Jetson's barrel plug measured at 5.0 to 5.2 V with the Jetson unplugged.

## First run

Wheels off the ground for the first three lines. Every value in the right column is what the design predicts, not what a robot has shown.

| Do | Expect |
| --- | --- |
| Motor switch on, USB console open | `ble: advertising as OLIVAW-ROVER`; the motors are silent and turn freely by hand (drivers released) |
| Roll each wheel forward by hand | its speed in the health frame is positive; if not, see guide 04 |
| Drive forward at 20 percent from the app | all four wheels turn forward at about 100 mm/s and stop within a second of letting go |
| Put it on the floor, drive one metre | the odometry frame reports about 1000 mm; guide 05 makes it exact |
| Compute switch on | the Jetson boots; the health frame shows the compute pack voltage |

| If | Then |
| --- | --- |
| a wheel spins up alone and the robot releases the motors | that encoder counts backwards: flip its sign (guide 04). The firmware caught it |
| the board resets when the motors start | the 1000 uF capacitor at the drivers is missing, or the small converter is set below 5 V |
| no boot messages with the rear right wheel in one position | the rear right encoder holds GPIO15 low at reset: harmless, turn the wheel a little (see the pin map) |
| the robot turns less than the app asks | normal for skid steer before calibration: guide 05 |

With the motor switch on, the lidar (fed by the small converter on that rail) turns about ten times a second, and its returns become the map:

<p align="center"><img src="img/fig-lidar.png" width="80%"></p>

Next: [05 Odometry calibration](../05-odometry-calibration.md) and [06 The square test](../06-the-square-test.md). What the simulator predicts for them:

| <img src="img/sim-umbmark.png" width="390"> | <img src="img/sim-square-test.png" width="390"> |
| :---: | :---: |
| **Calibration, simulated** | **Square test, simulated** |

## E  The Vector shell (optional)

<p align="center"><img src="img/hero-shell-color.png" width="80%"></p>

A white hull that falls towards the back, a black swept visor over the camera, a sharp glacis on a flexible splitter, pitched wings with black skirts, turbine hub caps. It bolts onto the finished robot; nothing of A to D is printed again. **Build and bring up the bare robot first** and identify its motors ([04 Encoder and motor bring-up](../04-encoder-and-motor-bring-up.md)), then fit the shell. The design, its checks and what is still open: [`docs/design/2026-12-redesign-d.md`](../design/2026-12-redesign-d.md).

<p align="center"><img src="img/shell-exploded.png" width="80%"></p>

**Print it** from the ready plates in [`hardware/print`](../../hardware/print/PLATES.md), one folder per spool. Every part lies as it prints, no shell part needs supports, 0.2 mm layers, 4 walls, a 3 mm brim. **White PETG**: hull, glacis, wings. **Black PETG**: visor, collar, tail, diffuser, skirts, and the two options. **Black TPU 95A**: splitter and whip (3 walls, 10 % gyroid). **Orange PLA+** and **red PETG**: the small inlays. Two options: an OLED eye in the glacis (with its bezel; without it, glue the `eye_blank` plate over the window) and a droid voice (speaker box, buzzer, amplifier).

| <img src="img/part-shell-cap.png" width="150"> | <img src="img/part-shell-splitter.png" width="150"> | <img src="img/part-shell-glacis.png" width="150"> | <img src="img/part-shell-tail.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **4 x** hub cap | **1 x** splitter (TPU) | **1 x** glacis | **1 x** tail bulkhead |

| <img src="img/part-shell-diffuser.png" width="150"> | <img src="img/part-shell-hull.png" width="150"> | <img src="img/part-shell-collar.png" width="150"> | <img src="img/part-shell-visor.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** diffuser | **1 x** hull | **1 x** lidar collar | **1 x** visor |

| <img src="img/part-shell-wing.png" width="150"> | <img src="img/part-shell-skirt.png" width="150"> | <img src="img/part-shell-mast.png" width="150"> | <img src="img/part-shell-name.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **2 x** wing | **2 x** skirt | **1 x** whip and tip | **2 x** name plate |

| <img src="img/part-shell-model.png" width="150"> | <img src="img/part-shell-tag.png" width="150"> | <img src="img/part-shell-inlay.png" width="150"> | <img src="img/part-shell-bezel.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** model plate | **2 x** tag | **24 x** orange or red inlay | **1 x** eye bezel |

| <img src="img/part-shell-box.png" width="150"> |
| :---: |
| **1 x** speaker box |


> **Warning.** **The hub caps, plates and tags change colour.** Slice their plate with a pause **at 1.6 mm** (after layer 8 with 0.2 mm layers). Print the start in black PLA+, swap to orange PLA+ at the pause. Both must be PLA+: PETG and PLA do not bond to each other.

| Hardware | Count | Where |
| --- | --- | --- |
| M3 x 8 | 16 | 2 tail to deck, 2 diffuser, 2 + 2 hull (feet, back), 4 visor, 2 collar, 2 wings (back) |
| M3 x 12 | 6 | 2 splitter, 2 glacis, 2 wings (front posts, in place of two M3 x 8) |
| M3 nut | 4 | 2 splitter, 2 diffuser |
| M3 heat-set insert | 16 | 4 upper deck, 6 hull roof, 2 glacis, 2 tail, 2 wings |
| M2 x 6 countersunk | 26 | 12 hub caps, 8 skirts, 6 plates. Which lengths the kits hold is `[measure]` |

**Inserts first**, at about 230 °C for PETG, flush or 0.2 mm below the surface. Upper deck: one into each boss beside the lidar tower (from the top) and one into each of the two blocks at the back (from behind). Hull: six into the roof, from the top, four beside the lidar hole and two behind it. Glacis: two from below. Tail: two from behind, near the top. Wings: one in the block at the back end of each, from behind.

**Glue the inlays on the bench**, before the part that carries them goes on: a drop of cyanoacrylate each. Orange: two bars on the splitter, two slashes on the glacis, two strips on the visor's brow, three lamps in the slits of each cheek, two slashes on each side of the hull, two on each wing. Red: a strip in each pocket of the tail and a tip on each wing's front corner. The R-01 tag goes on the hull's left side, P2 on its right.

### E1  Hub caps  (x 4)

**You need:** 1 x hub cap, 3 x M2 x 6 countersunk

<p align="center"><img src="img/e1.png" width="640"></p>

Caps `l` go on the left wheels, `r` on the right: the blades sweep back on both sides. Hold the cap on the wheel's outer face with its holes over the three small holes in the rim band. The M2 cut their own thread. Right when: the cap sits flat and the wheel turns without touching anything.

### E2  Splitter

**You need:** 1 x splitter (TPU), 2 x M3 nut, 2 x M3 x 12 (green)

<p align="center"><img src="img/e2.png" width="640"></p>

Push an M3 nut into each hex pocket under the tongue. Slide the tongue under the front of the chassis and put two M3 x 12 down through the chassis into the nuts. Right when: it sits square and gives a little when you push it.

### E3  Glacis

**You need:** 1 x glacis, 2 x M3 x 12 (green), 1 x eye bezel

<p align="center"><img src="img/e3.png" width="640"></p>

Eye: the OLED goes behind the window on foam tape, pins down; glue the bezel on (size `[measure]`). Take out the top screws of the **two front posts**. Lower the glacis onto the splitter, its flange on the upper deck over the posts' holes. Two M3 x 12 go up through the splitter. Leave the front posts open for the wings.

### E4  Tail and diffuser

**You need:** 1 x tail bulkhead, 1 x diffuser, 2 x M3 nut, 4 x M3 x 8 (blue)

<p align="center"><img src="img/e4.png" width="640"></p>

The tail stands against the back of the decks, the switches come through its round holes: two M3 x 8 into the deck's rear blocks. The diffuser goes on the tail's outside, two M3 x 8 through both into nuts held behind. Right when: both switches still click freely.

### E5  Voice (optional)

**You need:** 1 x passive buzzer, 1 x PAM8403 board, 1 x speaker box, 1 x 1020 speaker

<p align="center"><img src="img/e5.png" width="640"></p>

Only for the droid voice. Push a pin through the seven thin grille holes in the tail, from the inside, and press the buzzer into the ring behind them. Stick the PAM8403 under the upper deck, over the 5 V converter. Open the port in the **left wing** with a 5.5 mm drill turned by hand, glue the speaker over it, face to the skin, and stick the box over the speaker with foam tape on its rim; seal the wire's hole with glue. Sizes `[measure]`; the wiring comes with the voice kit.

### E6  Hull

**You need:** 1 x hull, 4 x M3 x 8 (blue)

<p align="center"><img src="img/e6.png" width="640"></p>

Lower the hull over the lidar until its two feet stand on the bosses beside the lidar tower. The two feet's screws go down through the large holes in the roof, on a ball-end 2 mm key with a dab of grease to hold them (key at least 70 mm long). Then two M3 x 8 from behind into the tail. The notch on the right is for the Jetson's connectors; with the Orin Nano Super their room is `[measure]`.

### E7  Visor and collar

**You need:** 1 x visor, 1 x lidar collar, 6 x M3 x 8 (blue)

<p align="center"><img src="img/e7.png" width="640"></p>

The collar goes round the back of the lidar: two M3 x 8. The visor's two arms lie on the roof beside the lidar and cover the access holes: four M3 x 8. Right when: the camera tilts to 20 degrees without touching the visor and the lidar's window is free all round.

### E8  Wings

**You need:** 2 x wing, 2 x M3 x 12 (green), 2 x M3 x 8 (blue)

<p align="center"><img src="img/e8.png" width="640"></p>

Each wing lies over its battery: the front tab on the glacis flange, one M3 x 12 through tab, flange and deck into the post (the short arm of the key, under the camera), one M3 x 8 from behind through the tail. **The wing is the battery door**: two screws, then lift the pack about 26 mm, slide it 15 mm back and take it out sideways (pack size `[measure]`).

### E9  Skirts

**You need:** 2 x skirt, 8 x M2 x 6 countersunk

<p align="center"><img src="img/e9.png" width="640"></p>

Ribs inwards, fin to the back: four M2 x 6 into the edge of each wing. The skirt comes off with its wing. Right when: a spinning tyre does not touch the arches; the drawing leaves 6.7 mm.

### E10  Whip and plates

**You need:** 1 x whip and tip, 2 x name plate, 1 x model plate, 6 x M2 x 6 countersunk

<p align="center"><img src="img/e10.png" width="640"></p>

Glue the red tip on the whip and press the whip into the socket on the left wing. Name plates on the skirts, model plate on the back of the hull, two M2 x 6 each.

<p align="center"><img src="img/hero-shell-color-back.png" width="72%"></p>

**Then tell the software.** Set `fitted = true` under `[shell]` in `hardware/params.toml` and regenerate: `cd sim && uv run rover codegen && uv run rover fixtures`, then `hardware/cad/cad.sh`, then `scripts/verify.sh`. Nothing in the firmware depends on the shell; the CAD report then gives the mass and balance with it. The shell adds about 303 g with both options (15 % of the robot, an estimate): **weigh it and run the motor step test of doc 04 again** before trusting the speed loop's gains.

## About this manual

The pictures are drawn from `hardware/cad/olivaw-rover-assembly.step` by the scripts in [`tools/`](tools/); the text lives in `tools/content.py` and `tools/content_build.py` and `tools/content_shell.py`. To rebuild everything after a CAD change, run `./build.sh` in this folder.
