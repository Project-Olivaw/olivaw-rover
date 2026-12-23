# Olivaw Rover redesign: the Pathfinder shell

December 2026. The robot is still designed and simulated, not built.

> **Superseded on 23 December 2026.** The Vector shell replaced the Pathfinder in `hardware/cad/shell/`
> ([stage D](2026-12-redesign-d.md)). These notes are kept as written; the Pathfinder's parts, pictures and
> scripts are in the history at commit `752004e`.

- **Stage A** (below, kept as it was written): three shell concepts to choose from, as massing
  models in `docs/design/concepts/` around the mechanism the CAD already has.
- **Stage B** ([jump](#stage-b-the-pathfinder-detailed)): the owner chose A, the Pathfinder wedge,
  on today's 80 mm wheels. It is now 21 printable parts in `hardware/cad/shell/`, checked on the CAD
  by `hardware/cad/cad.sh`, a variant the bare robot does not need.

![The Pathfinder shell on today's robot](img/pathfinder-front.png)

## Stage A: three shell concepts

Stage A changed no printable part, STL, parameter or generated file.

The brief: the rover should look like a real rover, cool and sci-fi, not a brick on four wheels.
The reference is Doug Chiang's explorer sketch (roadmap `sk-rover-explorador`): a low wedge hull
with the wheels outside the body, oversized wheels with hub caps, stepped plates that let the
chassis show between them, and a mast and sensor dome on the rear deck. We take that language, not
the drawing.

![The three concepts, same view and scale](img/concepts.png)

Today's robot, for comparison: [`docs/manual/img/hero.png`](../manual/img/hero.png).

## What does not move

The mechanism is the CAD's own: chassis, decks, posts, motor mounts, the four JGA25-370, both
BTS7960, both 3S packs, the ESP32 carrier and IMU, the Jetson, the lidar tower, the camera cradle,
all placed by `hardware/cad/build.py` from `params.toml`. Every concept keeps:

- **track 188 mm, wheelbase 144 mm** (odometry and the EKF depend on them);
- **the lidar pose**: x = 41 mm, scan plane at z = 188.8 mm. No shell part touches the lidar tower:
  the lidar stays on its own rigid mount, as the sketch entry asks;
- **the IMU** where it is (concept A lifts it 8 mm in z, which a yaw-rate gyro does not see);
- **the camera cradle** and its three tilts (0, 10, 20 degrees);
- the battery bays and the two power switches.

## How the concepts were checked

`docs/design/concepts/build.sh` builds each concept, runs `concept_checks.py` and draws the
pictures with the manual's renderer (`docs/manual/tools/scene.py`: colours by name prefix, brand
spools, outlines, its lights). The checks are measured on the CAD, not by eye:

| Check | How |
| --- | --- |
| Interference | every shell part against every mechanism part (more than 1 mm3 shared fails), and against the camera and cradle at 10 and 20 degrees of tilt |
| Tyre gap | distance from every shell part to the cylinder a spinning tyre sweeps; at least 4 mm |
| Lidar | every part that enters the slab from 4 mm under to 10 mm over the scan plane fails, unless the concept names it; for a named part the hidden angles are computed from its intersection with the slab |
| Camera | the Astra Pro's view as a solid (66.1 x 49.5 degrees, the widest of the published depth and colour fields, out to 600 mm) at 0, 10 and 20 degrees, against every shell and mechanism part |
| Bed | each part's oriented bounding box: lying on its largest face it fits 200 x 200 mm |
| Mass | volume x density x share of solid (0.9 for 2 mm plates, 0.4 to 0.6 for thick parts, 0.25 for the TPU nose); the 120 g wiring guess included |
| Drive | JGA25-370 seller table scaled to 11.1 V (3S nominal): stall 0.544 N m, 118 rpm; turning on the spot needs mu W L / (4 B) per wheel (mu = 0.8 `[measure]`); a 15 degree ramp; 3 % rolling resistance |
| Air | open area for the Jetson's air in and out, each against a 40 mm fan (1257 mm2) |

Field-of-view sources: Orbbec's Astra series page lists depth 58.4 x 45.5 degrees and colour
66.1 x 40.2 degrees ([orbbec.com, Astra series](https://www.orbbec.com/products/structured-light-camera/astra-series/));
Orbbec's shop lists 60 x 49.5 degrees for the Astra Pro Plus
([shop.orbbec3d.com](https://shop.orbbec3d.com/Astra-Pro-Plus)). The check uses the widest of each,
66.1 x 49.5 `[measure]`.

## A. Pathfinder wedge

![A, three-quarter front](img/rover-a-front.png)

**What it is.** The closest to the sketch. The wheels grow from 80 to 96 mm and get orange rims and
big hub caps, so they lead the silhouette. A black TPU nose and a white glacis folded along a centre
ridge make the low wedge under the camera. Over each battery sit two stepped hatch plates, and above
the wheels runs a rail with the name. Behind the lidar, the carapace is three stepped plates whose
gaps are the Jetson's air intake, carried by two spines that lean in, each with four slanted gills
(the exhaust). A white crown frames the lidar's base like the sketch's sensor dome, and a short
antenna mast with a yellow tip stands on the rear shoulder, under the scan plane. The rear bulkhead
carries the switches and the model plate.

**References it answers.** Wheels outside a low body, oversized wheels with hub caps, stepped plates
with the chassis showing between them, a dome and a mast (the mast kept low: the sketch entry's own
rule 2).

**The wheel change, run through the pipeline.** Bigger wheels lift everything they carry by 8 mm,
except the lidar: `lidar_platform_z_mm` is absolute, so the tower comes out 8 mm shorter and the scan
plane stays at 188.8 mm. A copy of the repository with two numbers changed
(`drive.wheel_diameter_mm` 80 to 96, `cad.chassis_z_mm` 54 to 62) went through
`rover codegen`, `rover fixtures`, `rover pi`, `pytest` and `cad.sh` (in a scratch folder; nothing
here changed):

- `cad.sh`: all checks pass. 2081 g without a shell, centre of mass z = 95.2 mm, tip-over 44 / 33
  degrees, ground clearance 32 mm, camera at 20 degrees reaches z = 179.7 mm (plane 188.8).
- Generated constants: `M_PER_COUNT` 0.1221 to 0.1465 mm per count; the PI's motor gain 0.536 to
  0.643 m/s, so `PI_KFF` 1.865 to 1.554, `PI_KP` 1.243 to 1.036, `PI_KI` 15.54 to 12.95. The PI
  step response is unchanged: no overshoot, 63 % rise in 0.08 s.
- `pytest`: 17 pass, 3 fail, all three on worked numbers written for 80 mm (derivations 01, 04 and
  06: one tick of odometry, the PI gains, the speed quantum 1.526 to 1.831 mm/s). Stage B rewrites
  those worked numbers first, as the repository's rule asks.
- Calibration is still all 1.0, so no measured number is lost. The sketch entry froze the radius
  for a calibrated robot; this one has not been calibrated yet.

**Why the wheels are worth it.** At 11.1 V the 80 mm wheel cruises at about 491 mm/s: today's
`max_speed_mm_s = 500` is out of reach (1.9 % short) on a nominal pack. At 96 mm it cruises at
586 mm/s, 17 % above 500. The price is torque: turning on the spot takes 31 % of stall instead of
22 %.

| Part | Spool | Print | Mass (g) |
| --- | --- | --- | --- |
| tyre x4 (96 mm, 22 lugs) | black TPU 95A | flat on its side | 46.5 each |
| rim x4 (same hub and D bore as today) | orange PLA+ | web down | 25.3 each |
| hub cap x4 (clips to the rim's lip, never the shaft) | orange PLA+ | face up | 10.4 each |
| hatch x4 (front and rear, per side) | white PLA+ | flat, outer face up | 8.5 each |
| name rail x2 | white PLA+ | on its back, letters up | 7.5 each |
| carapace step x3 (folded side flaps) | white PLA+ | upside down, flaps at 45 degrees | 5.7 to 7.8 |
| spine x2 (gills) | white Rapid PETG | flat on its side | 11.7 each |
| crown around the lidar | white PLA+ | top face on the bed | 5.8 |
| glacis | white PLA+ | ridge up, or split at the ridge | 16.1 |
| nose bumper | black TPU 95A | underside down | 27.1 |
| rear bulkhead (switches, model plate, slots) | white Rapid PETG | flat, back face up | 23.7 |
| tail plate | white PLA+ | flat | 5.7 |
| mast, tip | black PETG, yellow matte PLA | standing | 2.3 |
| pylon x4 (top hull on magnets) | black PETG | standing | 1.8 each |

![A, side](img/rover-a-side.png)
![A, top](img/rover-a-top.png)
![A, three-quarter rear: model plate and switches](img/rover-a-rear.png)
![A, camera at 20 degrees: its view and the scan plane](img/rover-a-pose.png)

## B. Ranger armour

![B, three-quarter front](img/rover-b-front.png)

**What it is.** A closed armoured hull on today's 80 mm wheels. Four faceted orange fenders arch
7 mm over the tyres; sloped cheek plates over the batteries are the battery hatches; a vertical
band carries the name and the louvred roof (six slots, the Jetson's intake). The lidar sits in a
turret ring 3 mm clear of its base. A wide hood on two ears shades the camera like a visor. Below
the camera, a ridged glacis and a TPU nose. At the back, a rear plate with the switches and the
model plate, and the tall mast: a 146 mm black rod with an ice-blue beacon cap.

**References it answers.** Armoured, layered plates, the mast as the tallest thing; wheels partly
covered rather than fully outside.

**The mast's price, measured.** The mast crosses the scan plane 150 mm behind the lidar's axis and
hides the angles 163.5 to 166.5 degrees: a 3.0 degree shadow behind the left rear corner, about 4
of the C1's 500 points per turn (0.72 degree resolution at 10 Hz, Slamtec's C1 data sheet
`[measure]`). The rover's software has no angular mask today: B needs one in the scan filter (a
constant sector, with a test) before mapping. The robot also grows from 200 to 249 mm tall, which
the sketch entry wanted to avoid (furniture already mapped). A mast that stays under the plane (as
in A) removes both costs and most of the look.

| Part | Spool | Print | Mass (g) |
| --- | --- | --- | --- |
| fender x4 (faceted arch) | orange PLA+ | on its side, the arch flat on the bed | 12.2 each |
| hub cap x4 | black PETG | face up | 8.3 each |
| cheek x2 (battery hatch) | white PLA+ | flat, outer face up | 19.0 each |
| skirt x2 (between the wheels) | white PLA+ | flat | 7.0 each |
| name band x2 (carries the roof) | white Rapid PETG | on its back, letters up | 10.9 each |
| roof (six intake slots) | white PLA+ | flat | 20.9 |
| turret ring | white PLA+ | flange on the bed | 11.9 |
| hood, ears x2 | white PLA+, white Rapid PETG | upside down; flat on its side | 20.8; 6.0 each |
| glacis | white PLA+ | ridge up | 13.9 |
| nose bumper | black TPU 95A | underside down | 21.8 |
| rear plate | white Rapid PETG | flat, back face up | 35.8 |
| mast, beacon | black PETG (or a 6 mm carbon tube), ice blue matte PLA | lying down; standing | 8.4; 2.5 |

![B, side](img/rover-b-side.png)
![B, top](img/rover-b-top.png)
![B, three-quarter rear](img/rover-b-rear.png)
![B, camera at 20 degrees and the lidar shadow in red](img/rover-b-pose.png)

## C. Expedition frame

![C, three-quarter front](img/rover-c-front.png)

**What it is.** An open expedition rover: the electronics stay in view on purpose, framed by a red
roll cage. Two side hoops (flat-printed, 8 x 8 mm bars, legs raked) run wider than the camera, so
nothing of the cage enters its view; a rear bar, a rack bar behind the lidar and a black light bar
with four yellow lamp lenses over the camera join them, all under the scan plane. Red bull bars
front and rear carry the hoops' feet and bolt to the chassis. A slotted roof rack sits over the
Jetson, two white door panels carry the name, a whip antenna stands on the rear bull bar, and the
hub caps are black, beadlock style. Red is the accent, so the rims are reprinted in black.

**References it answers.** Frame and plates with the chassis showing, the wheels outside the body,
a sensor-forward roof line. It is the furthest from the sketch's wedge and the easiest to service:
the batteries lift out from above, between the doors and the deck.

| Part | Spool | Print | Mass (g) |
| --- | --- | --- | --- |
| side hoop, front and rear halves x2 (lap joint at x = 0) | red PETG | flat, 8 mm tall | 11.7 to 11.9 each |
| rear bar, rack bar | red PETG | flat | 9.2 each |
| bull bar x2 (with arms to the chassis) | red PETG | arms on the bed | 20.1 each |
| light bar, lamp lens x4 | black PETG, yellow matte PLA | lamp face up; flat | 13.1; 0.2 each |
| roof rack (five intake slots) | white PLA+ | flat | 16.1 |
| door x2 (name) | white PLA+ | on its back, letters up | 18.6 each |
| model plate | white PLA+ | flat, letters up | 4.5 |
| hub cap x4 (beadlock) | black PETG | face up | 8.9 each |
| whip, tip | black PETG (or a steel whip), yellow matte PLA | lying down; standing | 1.7 |
| rims x4 (today's wheel STL) | black PETG instead of orange | as today | 14 each |

![C, side](img/rover-c-side.png)
![C, top](img/rover-c-top.png)
![C, three-quarter rear](img/rover-c-rear.png)
![C, camera at 20 degrees and the scan plane](img/rover-c-pose.png)

## Check results

Today's robot (from `hardware/cad/CAD_REPORT.md`): 2032 g, centre of mass (11.3, -0.9, 88.8) mm,
tip-over 46 / 34 degrees, 24 mm ground clearance, 200.3 mm tall (the lidar's top).

| | A Pathfinder wedge | B Ranger armour | C Expedition frame |
| --- | --- | --- | --- |
| Shell mass | 222 g, 10.9 % of today's robot | 304 g, 15.0 % (at the budget) | 215 g, 10.6 % |
| Wheel change | +87 g (96 mm rims and tyres) | none | none |
| Total | 2342 g | 2336 g | 2247 g |
| Centre of mass x, y, z (mm) | 9.8, -0.8, 95.4 | 10.1, -0.6, 91.0 | 9.5, -0.8, 90.5 |
| Tip-over, side / front (deg) | 44 / 33 | 46 / 34 | 46 / 35 |
| Ground clearance | 32 mm | 24 mm | 24 mm |
| Height, width (with caps), length | 200, 234, 250 mm | 249, 234, 248 mm | 200, 234, 256 mm |
| Interference, all tilts | none | none | none |
| Closest shell part to a tyre | 5.0 mm (name rail) | 4.7 mm (fender) | 7.0 mm (door) |
| Lidar plane | clear; highest part 184.0 mm (step 1) | mast hides 163.5 to 166.5 deg (3.0 deg) | clear; highest part 184.0 mm (light bar) |
| Camera view, 0 / 10 / 20 deg | clear | clear | clear |
| Bed (largest part) | name rail 196 x 15 mm | cheek 196 x 45 mm | hoop half 192 x 82 mm |
| Jetson air in / out (mm2) | 1536 / 3384 | 1680 / 2076 | 5600 / 8000 (open sides) |
| Turning on the spot, share of stall | 31 % (22 % today) | 26 % | 25 % |
| 15 degree ramp, share of stall | 15 % | 12 % | 12 % |
| Current per motor turning on the spot | 0.50 A | 0.42 A | 0.41 A |
| Cruise speed at 11.1 V vs 500 mm/s | 586 mm/s, +17 % | 490 mm/s, -2.1 % | 490 mm/s, -2.0 % |
| Odometry | 0.1465 mm per count | 0.1221 (unchanged) | 0.1221 (unchanged) |

The shell budget (the sketch entry's 15 % of the rolling mass) is taken against today's robot, the
stricter reading; against the total with the shell, B is 13 %. B's exhaust is the weakest and partly
an estimate (the gaps at the band ends are `[measure]`).

**The name and the model plate.** "OLIVAW ROVER" in Saira Expanded ExtraBold, 85 mm long, capitals
7.0 mm, debossed 0.6 mm in a side face on each side (A: the rails; B: the bands; C: the doors).
"PROJECT OLIVAW" over "P2" in Source Sans Pro Bold, capitals 6.4 and 6.2 mm, debossed 0.6 mm at the
back. No stroke is under 0.8 mm (`stroke.py` shrinks every glyph by 0.4 mm a side and none breaks).
The lettered parts print letters up, so debossed is what these concepts use; for orange letters,
stage B can raise them 0.6 mm on that up-facing face and swap filament at that layer. The name stays
"OLIVAW ROVER": it is the robot's name in `params.toml` and its Bluetooth name, and a model name
would be a second name for the same robot.

## Recommendation: detail A

A is the one that answers the brief and the sketch most directly (big capped wheels, a low wedge
nose, stepped plates with the chassis between them, a crown for the lidar, a mast), and it is the
only concept that also fixes a real problem: at a nominal pack voltage today's 80 mm wheels cannot
reach the 500 mm/s the firmware maps full scale to. It keeps the lidar pose and the overall height,
clears the scan plane and the camera at every tilt, and its shell is 11 % of the robot. Its cost is
two numbers in `params.toml` and three derivations' worked numbers, which is cheap now because
nothing is printed or calibrated yet.

If the owner wants more drama at the back, C's light bar and raked legs can join A in stage B
without touching any check. B's tall mast is the one idea not worth carrying over: a permanent lidar
shadow and 49 mm of height for a look.

## Open questions for the owner

1. Which concept (or which mix) goes to stage B?
2. A changes the wheel to 96 mm and lifts the chassis 8 mm (`wheel_diameter_mm`, `chassis_z_mm`).
   Accept it, or keep 80 mm wheels and only A's body?
3. Lettering: debossed in the white part, or raised and swapped to orange at the layer?
4. Battery hatches on two 6 x 3 mm magnets each (to buy) or on printed latches?
5. The Orin Nano Super's fan: where it sits and how tall the kit stands `[measure]`. A leaves 15 mm
   under its steps and 7.7 mm under the tail plate's lowest point over today's Jetson model; stage B
   needs the real number.

## Stage B: the Pathfinder, detailed

### What the owner decided

1. Concept A, the Pathfinder wedge, **on today's 80 mm wheels**: `wheel_diameter_mm` and
   `chassis_z_mm` stay as they are, so nothing in the firmware, the fixtures, the derivations or the
   odometry changes. The speed finding stays open (below).
2. Lettering **raised 0.6 mm and printed in orange** after a pause.
3. Battery hatches on **printed latches**, no magnets.
4. The Jetson Orin Nano Super's height and fan are unknown: keep **at least 15 mm over today's
   Jetson model everywhere** (the concept's tail plate was 7.7 mm over it) and mark the fit `[measure]`.
5. C's light bar over the camera, with yellow matte lenses, only if it passes every check. It does;
   it stays optional.

![Front](img/pathfinder-front.png)
![Side](img/pathfinder-side.png)
![Top](img/pathfinder-top.png)
![Rear: the model plate, the switches, the grille](img/pathfinder-rear.png)
![Camera at 20 degrees: its view and the scan plane, both clear](img/pathfinder-pose.png)

### The parts

25 designs, 35 printed pieces (29 without the two options: the light bar with its lenses, and the
voice pod), all in
`hardware/cad/shell/` and written by `cad.sh` to `hardware/cad/step/shell/` and
`hardware/cad/stl/shell/` (each STL lies as it prints). The print list, spools, orientations and
masses are in `hardware/cad/CAD_REPORT.md` and `hardware/bom.md`; the assembly steps are chapter E
of the manual.

| Part | Spool | How it holds |
| --- | --- | --- |
| hub cap x4: an orange rim, six spokes, a hex boss | orange PLA+ | three M2 x 6 countersunk into pilot holes in today's wheel |
| nose | black TPU 95A | a tongue under the chassis, two M3 x 12 into nuts |
| glacis, left and right | white PLA+ | its bottom edge in the nose's groove, its flange on a front post |
| side rail, left and right: the name blade, the end shoulders | white Rapid PETG | the front post's top screw (now M3 x 20), the bulkhead |
| battery hatch, left and right | white PLA+ | a tongue at the back, a snap leaf at the front |
| name plate x2, model plate | white PLA+, orange from the pause | two M2 x 6 countersunk each |
| spine, left (gills) and right (connector window) | white Rapid PETG | a foot on an upper-deck boss, the bulkhead |
| step 1 to 3, crown | white PLA+ | two M3 x 8 each into inserts in the spines |
| bulkhead | white Rapid PETG | lips under the chassis, six M3 x 8 into inserts |
| mast, beacon | black TPU 95A (a flexible whip), yellow matte PLA | a socket in the left rail |
| livery: two glacis stripes, four hazard chevrons | orange PLA+, yellow matte PLA | glued on; pressed into pockets |
| light bar, four lenses (optional) | black PETG, yellow matte PLA | the crown's two front screws (M3 x 16) |
| voice pod (optional): the speaker's sealed back cavity | black PETG | two M3 x 20 up through the right rail's rear block into inserts |

Walls are 2.4 mm where a part carries load (rails, spines, glacis, bulkhead) and 2.0 mm for the
covers (steps, crown, hatches). Panel lines are 1.2 mm V grooves (45 degree flanks print face down
without support), the bulkhead's and the spines' outer edges are chamfered 0.8 mm, the plates have cut
corners. Fasteners: 22 M3 button heads (two of them, M3 x 20, replace the front posts' M3 x 8),
18 M3 heat-set inserts, 2 M3 nuts and 18 M2 countersunk, all from the owned kits; 4 of the inserts
go into the frame's new bosses. The voice pod adds two M3 x 20 and two inserts.

**The frame changes, all harmless on the bare robot.** Two M3 holes in the chassis for the nose,
two insert bosses on the upper deck for the spines' feet, two rear blocks on the upper deck with
inserts for the bulkhead, three M2 pilot holes in each wheel's outer face. The frame is printed once
and serves both variants.

**The lettering.** "OLIVAW ROVER" (capitals 7.0 mm) and "PROJECT OLIVAW | P2" (capitals 6.0 mm), both
in Saira Expanded ExtraBold, raised 0.6 mm on plates 2.0 mm thick that print face up. With 0.2 mm
layers, **pause at 2.0 mm** (before layer 11), swap to orange, print the last three layers. The
glyph outlines go through Lázaro's `glyphs.py` (copied, unchanged; it cleans Saira's R, which OCCT
cannot extrude as the font draws it). No stroke is under 0.8 mm: every glyph survives 0.4 mm off
each side (`shell/checks.py`).

### The variant and the order

`[shell] fitted` in `hardware/params.toml` is **false** by default (roadmap rule 7: the bare frame
stays buildable and is the default). The order:

1. Build the bare robot, bring it up (docs 02 to 04) and identify the motors (the step test of
   doc 04 measures the time constant the PI gains come from).
2. Print and fit the shell (manual chapter E), set `fitted = true`, regenerate:
   `cd sim && uv run rover codegen && uv run rover fixtures`, then `hardware/cad/cad.sh`, then
   `scripts/verify.sh`. Nothing in the firmware or the fixtures depends on the shell; `cad.sh`
   puts the shell into the assembly STEP (the manual's and the README's pictures follow it).
3. Identify again with the shell on: it adds 278 to 300 g (14 to 15 % of the robot), and the motors' time
   constant `[measure]` may move with it.

### The droid voice (reserved, optional)

Added on 21 December at the owner's request, while the `olivaw-voice` kit is built elsewhere.
Nothing depends on it, and the plain shell stays complete without it (`hardware/cad/shell/voice.py`):

- **Buzzer.** A ring on the bulkhead's inner face, low on the right beside the power switch
  (y = -54, z = 97 mm), holds a passive buzzer about 12 mm round `[measure]`, or the buzzer of a
  KY-006 board (about 18.5 x 15 mm `[measure]`; the board fits behind the ring, above the chassis).
  It sounds out through seven 2 mm holes that are a **knock-out**: they stop 0.4 mm short of the
  back face (the first two layers), so a bulkhead without a buzzer shows no holes. Push a pin through.
- **Speaker pod**, a separate optional part in black PETG on the right rear shoulder, opposite the
  mast. A sealed box with 1.6 mm walls (4 perimeters), its open bottom sealed on the shoulder with
  0.5 mm foam tape `[measure]`: **16.1 cm3** of back cavity behind a 1 W 8 ohm "1020" micro speaker
  `[measure]`, which fires sideways through a 5.5 mm port. Two M3 x 20 come up through the right
  rail's rear block into inserts in the pod's two bosses (fit the pod before the rail goes on).
  Without the pod those two holes are closed by 0.6 mm at the shoulder (knock-outs: drill them with
  3.4 mm). The bosses hang from the walls as 45 degree corbels, so the pod prints top down without
  supports. The speaker's wire goes through a 3 mm hole in the inner wall (glue it shut) into the
  right spine's connector window.
- **Amplifier.** A Mini PAM8403 board (about 22 x 18 mm `[measure]`) on foam tape under the upper
  deck, over the 5 V converter, 27 mm or more from the motor drivers and the motor wire slots.
- **Checked** like every other part: no interference (the three bought voice parts are drawn as
  blocks and checked against the frame and the shell), the cavity between 15 and 20 cm3, the bed,
  overhangs, one piece, and the mass, below.

### The livery: armour, not boxes (21 December)

After the owner turned down the self-balancer's first shell as "a bunch of squared boxes", the
Pathfinder got a pass for texture and livery, inside the same checks and mass budget
(`hardware/cad/shell/livery.py`):

- **Glacis chevron.** An orange PLA+ strip, 1 mm thick, glued on each glacis half; the two meet at
  the seam as a chevron pointing up the nose.
- **Stencil numbers.** "R-01" debossed 0.6 mm into each battery hatch, reading from its own side
  (capitals 8.5 mm, so no letter's pocket is a bridge over 60 mm2 when the hatch prints face down).
- **Honeycomb.** Three panels of 4.2 mm hex windows over the rear half of each hatch, between the
  stiffening ribs (the pack shows through; 1.9 g off each hatch), and a honeycomb grille in the
  bulkhead over the rear motor driver in place of four slots.
- **Hazard marks.** Two yellow chevrons beside each power switch: 0.8 mm pockets in the bulkhead's
  back face, filled with yellow matte PLA inlays.
- **Panel lines** along the steps and the crown; the voice pod is faceted (45 degree chamfers on
  three top edges, which print without supports); the mast is a **flexible TPU whip**.

With all of it the shell weighs 300 g with both options, 4 g less than before the pass.

### What changed from the concept

- **The wheels stay 80 mm.** Nothing is lifted: the IMU stays, the tower is not shortened, no
  derivation number moves. The hub caps screw to today's wheel (three M2 pilot holes on its rim
  band at a 33 mm radius) instead of clipping to a new rim, and they open up between six spokes
  (6.5 g each).
- **The name rail is a side rail** with a name blade over the wheels, the end shoulders, a ledge
  for the hatch and the mounts. The name is a separate plate with raised letters (the concept
  debossed them), screwed to the blade.
- **Four magnet hatches became two latched hatches**, one per battery, recessed 2.4 mm in the
  shoulder line. The opening runs from x = -70 to 80 mm so a pack comes out: the check lifts it
  26 mm, slides it 15 mm back and 9.5 mm out, then over the shoulder (pack size `[measure]`).
- **The glacis is split** at its ridge into two halves that print face down, a 0.2 mm seam on the
  centre line.
- **No pylons, no magnets, no tail plate.** The spines bolt to the deck and the bulkhead; the
  steps and the crown bolt to the spines. Step 3 runs back to the bulkhead.
- **The spines lean in 2 mm, not 4.** Leaning 4 mm put the right spine within 15 mm over the
  Jetson's edge (the board sits 4 mm right of centre). The right spine has one connector window
  instead of gills: the Jetson's connectors face right.
- **The light bar from C** is on, optional, under the scan plane by 5.2 mm.
- **Mass, not looks, drove three changes:** the bulkhead is 2.4 mm instead of 3, the nose is hollow
  from the top (under the glacis, where it does not show; a hollow from below would need supports
  in TPU), and the covers are 2.0 mm.

### Checks, on the real parts

All in `hardware/cad/CAD_REPORT.md`, run by `cad.sh` and `scripts/verify.sh`:

| Check | Result |
| --- | --- |
| Interference (frame, bought parts, other shell parts; camera at 0, 10, 20 degrees) | none over 1 mm3 |
| Closest shell part to a spinning tyre | bulkhead, 4.5 mm (at least 4) |
| Lidar scan plane, z = 188.8 mm | clear; highest part the light bar at 183.6 mm, then the beacon at 183.5 |
| Camera view, 66.1 x 49.5 degrees `[measure]`, at 0, 10, 20 degrees | clear |
| Bed | every part as it prints; the longest is a side rail, 200 mm |
| Supports | none: the biggest face looking down steeper than 44 degrees is 54 mm2 (the ceiling of a stencil letter's pocket, bridged) |
| Jetson headroom over today's model | 15.2 mm at the closest point (a step boss on the right spine); the steps' undersides 17.4 to 29.4 mm |
| Jetson air | in 1468 mm2 (the two gaps between the steps), out 6510 mm2 (gills, connector window, bulkhead slots); a 40 mm fan is 1257 |
| Battery removal | both packs come out with the hatch off |
| Letters | capitals 7.0 and 6.0 mm, strokes 0.8 mm or more |
| Mass | with both options 269 g printed, 32 g of screws and inserts: 300 g, 14.8 % of the bare robot's 2033 g (budget 15 %, 305 g); without options 278 g (13.7 %), light bar alone 288 g, voice pod alone 291 g |
| Voice | back cavity 16.1 cm3 (15 to 20); speaker, buzzer and amplifier clear of every part |
| Balance with the shell | 2333 g with both options, centre of mass z = 92.1 mm (88.8 bare), tip-over 45 / 34 degrees |
| Drive, 11.1 V | turning on the spot 26 % of stall (22 % bare), a 15 degree ramp 12 % |

### Open points

1. **Speed.** On a nominal 3S pack (11.1 V) the 80 mm wheels cruise at about 490 mm/s, 2.1 %
   under the 500 mm/s the firmware maps full scale to (`drive.max_speed_mm_s`). The firmware's
   scale is not changed. Measure the top speed on the bench (doc 04) before deciding between
   lowering `max_speed_mm_s`, living with a saturated top end, or the 96 mm wheels of stage A.
2. **The Orin Nano Super** `[measure]`: its height, its fan and where the fan blows. The shell keeps
   15.2 mm over today's Jetson model and a connector window on the right.
3. **Screw lengths** in the owned kits `[measure]`, M3 x 16 and M3 x 20 above all; the M2 pilot
   size (1.6 mm) wants a test print in PLA+ and PETG.
4. **The hatch latch** (a 3 mm leaf, 1.5 mm nose): print one hatch and one rail first and try it.
5. **Orange caps on orange wheels.** Today's wheels print in orange PLA+, so the caps read as part
   of the wheel; black wheels would set them off. A spool choice, not a design change.
6. **Not sliced.** The supports check is geometric; slice each part before printing.
7. **Both options together leave 5 g of the mass budget** (300 g against 305 g). Weigh the printed
   parts: if the real shell is heavier, fit one option, not both.
8. **The voice parts** `[measure]`: the buzzer's diameter (the ring is 12.4 mm inside), the 1020
   speaker's size (the rails are 10.4 mm apart, 20 mm long), the PAM8403's height under the deck
   (5.5 mm allowed) and whether the foam tape seals the pod. Its electronics, pins and sounds come
   from the `olivaw-voice` kit.

## Not verified

- Stage B: nothing printed or weighed. Masses come from volume, density and a share of solid
  (`shell/parts.py`); screw masses from steel and brass. The fits (latch, pilot holes, insert
  bosses, the glacis groove, the voice pod's seal) have not been tried. The pack sizes, the camera's view and the
  Jetson's height are published or assumed values.
- Stage A: massing models only: no bosses, inserts, ribs, fillets or screws yet. Masses are volume times
  density times an assumed share of solid; the real parts get weighed.
- The camera's field of view, the C1's angular resolution, the turning friction (0.8), the Jetson
  fan's size and the motor table are published or assumed values, all `[measure]`.
- The 96 mm wheel ran through the pipeline in a scratch copy only; the three failing derivation
  tests were not rewritten.
- Nothing was printed. The pictures are renders.

## Files

- Stage B: `hardware/cad/shell/` (the parts, their checks and the report; `livery.py` the stripes,
  stencils, honeycombs and chevrons; `voice.py` the droid voice), built by `hardware/cad/cad.sh`;
  `pathfinder/make.py`, `render.py`, `build.sh` drew the pictures above (all of this: commit `752004e`). Manual chapter E:
  `docs/manual/tools/content_shell.py`, `shots_shell.py`, `shell_parts.py`.
- Video: not re-rendered. The E steps are not in `video/src/timeline.ts`'s shot list, so the video
  leaves them out. Cards to change when it is next cut: "title" and the thumbnail (`PROJECT.hero`,
  today the bare robot; `hero-shell` is drawn), "parts" ("21 printed pieces": the shell adds 35,
  optional), and an E chapter with shots for E1 to E12 if the shell is filmed.
- `concepts/base.py`: the mechanism, imported from `hardware/cad`, lifted for A.
- `concepts/geo.py`: plates, prisms, wheels, hub caps, lettering (glyph outlines cleaned with
  shapely: OCCT cannot extrude Saira's R as the font draws it).
- `concepts/concept_a.py`, `concept_b.py`, `concept_c.py`: the three concepts.
- `concepts/concept_checks.py`, `make.py`, `render.py`, `stroke.py`, `build.sh`: checks, STEP and
  numbers, pictures, lettering check, all of it in one command.
