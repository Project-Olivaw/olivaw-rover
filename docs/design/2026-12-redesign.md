# Olivaw Rover redesign, stage A: three shell concepts

December 2026. **Stage A: concepts to choose from, nothing detailed yet.** The robot is still
designed and simulated, not built. No printable part, STL, parameter or generated file was changed:
the concepts are massing models built in `docs/design/concepts/` around the mechanism the CAD
already has (`hardware/cad`, imported, not copied).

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

## Not verified

- Massing models only: no bosses, inserts, ribs, fillets or screws yet. Masses are volume times
  density times an assumed share of solid; the real parts get weighed.
- The camera's field of view, the C1's angular resolution, the turning friction (0.8), the Jetson
  fan's size and the motor table are published or assumed values, all `[measure]`.
- The 96 mm wheel ran through the pipeline in a scratch copy only; the three failing derivation
  tests were not rewritten.
- Nothing was printed. The pictures are renders.

## Files

- `concepts/base.py`: the mechanism, imported from `hardware/cad`, lifted for A.
- `concepts/geo.py`: plates, prisms, wheels, hub caps, lettering (glyph outlines cleaned with
  shapely: OCCT cannot extrude Saira's R as the font draws it).
- `concepts/concept_a.py`, `concept_b.py`, `concept_c.py`: the three concepts.
- `concepts/concept_checks.py`, `make.py`, `render.py`, `stroke.py`, `build.sh`: checks, STEP and
  numbers, pictures, lettering check, all of it in one command.
