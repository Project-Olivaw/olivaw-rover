# Olivaw Rover redesign, stage C: three bolder shells

December 2026. The robot is still designed and simulated, not built. Nothing here was printed.

> **Chosen on 23 December 2026: B, Vector**, "the most complete and very cyberpunk like but still
> original". It is detailed into printable parts in [stage D](2026-12-redesign-d.md).

Stage B's Pathfinder (`hardware/cad/shell/`, [stage B notes](2026-12-redesign.md#stage-b-the-pathfinder-detailed))
passes every check, but it reads as a white box on a deck with orange fenders, and its glacis looks
added on. The owner turned the same look down on the self-balancer and then approved ESTEL's Lantern
and the walker's Vanguard hull. Stage C is three concepts in that language, each a full CadQuery
model around the real frame, checked like stage B, rendered in Blender. **Choose one**; it then gets
detailed into `hardware/cad/` as stage B was. Nothing in `hardware/`, the manual, the README or the
video changed in this round.

![The three concepts on one frame](img/v2-lineup.png)

## What stays

- The frame, unchanged: chassis, decks, posts, motor mounts, the four JGA25-370, both BTS7960, both
  packs, the ESP32 carrier and IMU, the Jetson, the lidar tower, the camera cradle and its three
  tilts, the 80 mm wheels. Track 188 mm, wheelbase 144 mm, the lidar pose and the IMU do not move.
- Every concept mounts on points the frame already has: the two nose screws in the chassis, the two
  spine bosses and the two rear blocks of the upper deck, the deck posts' top screws, the three pilot
  holes in each wheel. No frame part is reprinted.
- The language (`docs/design/work/shell-v2/`): faceted and chamfered volumes (45 degree chamfers),
  hexagonal and octagonal sections, armour plates with visible M2 and M3 heads, hex lattices and slot
  vents, an orange livery, "R-01" and "P2", yellow-black hazard inlays, red tips, a TPU whip, a face
  made of the depth camera, lamps and the optional OLED eye. Brand colours from
  `olivaw-makerkit/brand/tokens.json`: white body, orange accent, black mechanics, a little ice blue,
  red and yellow.

## How they were checked

`docs/design/work/shell-v2/checks2.py` runs stage B's checks on each concept's real parts, against the
frame and the bought-part models `hardware/cad/build.py` places (read only):

| Check | Rule |
| --- | --- |
| Interference | no part meets the frame, a bought part (voice and eye parts included) or another part over 1 mm3, camera at 0, 10 and 20 degrees |
| Tyres | at least 4 mm from the cylinder a spinning tyre sweeps (the hub caps ride on the wheel) |
| Lidar | every part under the scan plane (z = 188.8 mm) by 4 mm or more |
| Camera | nothing in the Astra's view (66.1 x 49.5 degrees `[measure]`) at 0, 10 and 20 degrees |
| Print | every part one piece, on a 200 x 200 bed as it prints, no face steeper than 44 degrees looking down over 60 mm2 |
| Jetson | 15 mm free over today's Jetson model; intake and exhaust each over a 40 mm fan's 1257 mm2 |
| Batteries | each pack lifts to z = 86 mm, slides 15 mm back and leaves sideways over the wheels, with only the doors off |
| Lettering | "OLIVAW ROVER" (7 mm), "PROJECT OLIVAW / P2" (6 mm) raised on stage B's plates; every text's strokes 0.8 mm or more |
| Mass | the shell, its options and its screws against 15 % of the bare robot: 305 g of 2033 g |
| Voice and eye | speaker box 15 to 20 cm3 with a 5.5 mm port, buzzer and PAM8403 spots clear; a 0.96 inch SSD1306 window and pocket; nothing depends on either |

Masses are volume times density times a share of solid (stage B's rule: 4 walls, 15 % infill); screws
from steel and brass. Vent areas are counted from the cut geometry (cells times cell area, slot
lengths). The supports check is geometric; nothing was sliced.

## A, EXPEDITION

![Concept A](img/v2-a-hero.png)

An expedition truck. A two-piece faceted carapace sits on the spine bosses and the rear blocks. An
octagonal sensor head frames the lidar like a turret. A black chevron brow sits over the camera, with
yellow lamp ears on hex pillars. Long side pods over the wheels are the battery doors, with fender
lips and hex windows. A black PETG tail carries the switches, red lamps and the buzzer grille. The
TPU nose bumper carries a hazard mark, and the white chin carries the OLED eye with black fangs.
Orange hex hub caps, a red-tipped hex whip on the left pod, and orange bands on the head, crown
and pods.

![Concept A sheet](img/v2-a-sheet.png)

- Strong points:
  - The clearest face: brow, ears and eye.
  - The sensor head reads as a real turret.
  - The pods are one part per side, so a battery change is two screws.
- Weak points:
  - The carapace splits at x = -8 with M2 splice tabs inside the walls.
  - The chin hangs on two hidden M3 screws. It wants a proper top fixing.
  - 2 g under the budget.
  - From the rear and top it still reads as a box.

## B, VECTOR

![Concept B](img/v2-b-hero.png)

A low cyberpunk wedge. A trapezoid hull with 55 degree side facets and a raked radiator tail covers
the Jetson and the lidar tower. Over the camera there is a wide black chevron visor with slit lamps;
round the lidar, a black collar. The sharp white glacis carries the OLED eye on a black TPU
splitter. Low flared white wings are the battery doors. They sit on black skirts with octagonal
arches over orange turbine hub caps. Orange forward slashes, red tips, a black bulkhead with red
light strips, and R-01 / P2 tags.

![Concept B sheet](img/v2-b-sheet.png)

- Strong points:
  - The sharpest, most sci-fi silhouette, and the most black.
  - The lightest printed shell.
  - The most exhaust area.
  - 13 g of the budget left.
- Weak points:
  - Each wing is 199.9 mm long on a 200 mm bed.
  - The 200 mm, 1.6 mm PETG skirts will flex.
  - The visor hangs on two M2 screws into the collar's 5 mm ends, and its cheeks are free.
  - The camera cradle shows between the glacis and the visor; the 20 degree tilt needs that gap.
  - The right wing, a mirror of the left, carries an empty whip socket.

## C, CANOPY

![Concept C](img/v2-c-hero.png)

A solarpunk field rover. Low white PETG flanks with orange greenhouse ribs leave the Jetson open to
the air under a small solar canopy, tilted 4 degrees. The canopy is a black panel with an ice blue
cell grid on slim black hexagonal struts. A sun visor and an orange octagonal collar sit round the
lidar. Hex-lattice cargo panniers over the wheels are the battery doors. The fascia carries the OLED
eye in a sunrise of slots. A black TPU kick strip with hazard marks, a black tail frame, petal hub
caps, and a leaf-tipped TPU whip with a red tip.

![Concept C sheet](img/v2-c-sheet.png)

- Strong points:
  - A silhouette no other robot in the family has.
  - The most Jetson headroom (22.9 mm) and the most air: the Jetson is in the open.
  - The friendliest face.
- Weak points:
  - The weakest structure. Each 1.6 mm flank spans 170 mm on two mounts and carries both roofs on
    struts. Stiffness was not analysed.
  - The strut walls round the inserts are about 2.3 mm.
  - The visor is a flat 108 x 164 mm plate, so warping is a risk.
  - The visor brim passes only 1.2 mm over the camera's highest point.
  - The collar is 0.8 mm under the lidar limit.
  - The most fasteners: 30 heat-set inserts.
  - The panel is printed and makes no power.

## Numbers

From each concept's `report.json`; every concept reports no problems on every check above.

| | A EXPEDITION | B VECTOR | C CANOPY | Rule |
| --- | --- | --- | --- | --- |
| Shell with options, g | 302.9 | 291.7 | 296.7 | 305 or less |
| Without options, g | 296.1 | 285.3 | 289.8 | |
| Voice option, g | 6.9 | 6.4 | 6.9 | |
| Printed / hardware, g | 279.5 / 23.4 | 267.0 / 24.7 | 255.7 / 41.0 | |
| Share of the bare robot | 14.9 % | 14.4 % | 14.6 % | 15 % |
| Tyre gap, mm | 5.97 | 6.33 | 6.0 | 4 or more |
| Highest part, z mm | 182.6 head | 183.0 collar | 184.0 collar | 184.8 or less |
| Under the scan plane, mm | 6.2 | 5.8 | 4.8 | 4 or more |
| Jetson headroom, mm | 19.4 | 17.2 | 22.9 | 15 or more |
| Intake / exhaust, mm2 | 2089 / 2082 | 2089 / 2976 | 1999 / 3954 | 1257 each |
| Speaker box, cm3 | 17.5 | 16.3 | 17.0 | 15 to 20, 5.5 mm port |
| Largest overhang face, mm2 | 54 | 58 | 52 | 60 or less |
| Battery doors | pods, name plates | wings, skirts, name plates, voice box | panniers, name plates | |
| Robot mass, g | 2326 | 2315 | 2307 | bare 2033 |
| Centre of mass, mm | (10.4, -0.6, 92.0) | (10.8, -0.5, 91.0) | (9.2, -0.6, 93.3) | bare (11.2, -0.9, 88.8) |
| Tip-over, side / front-back, deg | 45.5 / 33.8 | 45.8 / 33.9 | 45.0 / 33.9 | |
| Turn on the spot, % of stall | 26 | 26 | 25 | bare 22 |
| 15 degree ramp, % of stall | 12 | 12 | 12 | bare 11 |
| Cruise, mm/s | 490 | 490 | 490 | bare 491 |

The drive numbers come from stage B's model (`hardware/cad/shell/report.py`). Every concept costs the
motors about 4 points of stall on a spin and 1 on a ramp. None was over the budget, so nothing had
to be traded away.

## Cost

Grams per spool from the reports, then the fasteners. Nothing was sliced, so these are estimates.

| Spool | A | B | C |
| --- | --- | --- | --- |
| White PLA+ | 157 | 112 | 110 |
| White PETG | 22 | | 32 |
| Black PETG | 27 | 84 | 38 |
| Black PLA+ (with orange from 1.6 mm, a colour change) | 2 | 37 | 19 |
| Orange PLA+ | 38 | 2 | 38 |
| Black TPU 95A | 21 | 20 | 4 |
| Plates (white, orange from 2.0 mm) | 10 | 10 | 10 |
| Red, yellow, ice blue | 2 | 2 | 5 |
| Fastener items (screws, nuts, inserts) | 49 | 60 | 77 |

- At about USD 20 a kilogram, each shell is roughly USD 6 of filament.
- Every concept needs the six colours the brand already calls for (white, orange, black, red,
  yellow, ice blue) and one TPU.
- B is the most black PETG.
- C has the most screws: 20 M3 button heads, 8 M3 set screws, 30 inserts and 18 M2.
- A is between the two, with 14 M3, 24 M2, 8 inserts and 2 nuts.

## What Fusion would add

CadQuery built these as chamfered solids with every fixing modelled. It is good enough to prove the
envelope, not to print from. The chosen concept would get:

- Fillets and draft on visible edges. Today every edge is a chamfer, by choice.
- Ribs under the long thin skins: A's carapace roof, B's hull roof and skirts, C's flanks and visor.
- Snap fits or keys where screws stand in for alignment: A's splice tabs, B's wing-to-skirt joint,
  C's pannier.
- A real fixing for each face part: A's chin, B's visor, C's OLED clip.
- A slice in the slicer to confirm the overhang and bridge calls the geometric check makes.
- For C, a pocket sized for a real solar laminate if the canopy is ever to make power.

## Recommendation

**B, VECTOR**, if the owner's bar is the one to meet: it is the sharpest and least box-like of the
three. It also leaves the most budget (13 g), the lightest print and the most exhaust, and every
check passes with margin. Its fixes are known and small:

- A second visor mount through the cheeks into the collar's sides.
- Wing ends pulled in another 2 mm, or the wing split at the arch.
- A rib along each skirt.

**A, EXPEDITION** is the safe second. It has the strongest face, with the sensor head as a turret,
and the simplest battery change. It would get B's skirts and turbine caps if chosen.

**C, CANOPY** is the boldest idea and the best for heat. It needs the most engineering before it can
be trusted on a rover that bumps into furniture.

Whichever is chosen moves into `hardware/cad/shell/` as stage B did, with its numbers typed in
`hardware/params.toml`. The checks move into `hardware/cad/checks.py`, and the manual and video
follow.

## Rerun

```sh
cd docs/design/work/shell-v2
./run.sh build              # CAD and checks for a, b and c; report.json per concept
./run.sh                    # the same plus every Blender render, sheet and the lineup (about 8 minutes)
OUT=/some/dir ./run.sh render b   # one concept's pictures
```

| File | What it holds |
| --- | --- |
| `base.py`, `kit.py` | The frame, the plates, the voice and eye parts, and the geometry helpers. |
| `checks2.py` | The checks. |
| `assemble.py` | The report and the meshes. |
| `pictures.py`, `render_blender.py` | The images. |
| `a_*`, `b_*`, `c_*`, `concept_*.py` | The three shells. |

Designed and simulated, not built; nothing was printed, and every mass is an estimate.
