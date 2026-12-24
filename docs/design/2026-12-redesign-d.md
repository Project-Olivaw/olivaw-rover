# Olivaw Rover redesign, stage D: the Vector shell in full

23 December 2026. The robot is still designed and simulated, not built. No part of this shell was printed, fitted or
weighed: every number here is from the CAD, the slicer or a layer check, and every size of a bought part is
`[measure]`.

The owner chose concept B, Vector, from [stage C](2026-12-redesign-c.md): "seems the most complete and very cyberpunk
like but still original", where the others "look like generic squares". Stage D keeps its silhouette, pushes it further
from a box, repairs what the concept admitted (and what it did not), and replaces the Pathfinder in
`hardware/cad/shell/`. It stays a variant: `[shell] fitted = false`, and the bare robot builds without it.

![The Vector shell: six views and the numbers](img/d-sheet.png)

![Exploded](../manual/img/shell-exploded.png)

## What changed in the look

- **The hull falls to the back.** The roof drops 3.8 degrees from the lidar to the tail, the sides close in
  towards the front, the front edge leans back and the tail is raked, with radiator slots. The concept's roof was flat
  and its sides parallel. The hull's lower edge follows the wings, so the seam between them is one even line.
- **The visor is a swept chevron** with cheeks that wrap the camera, three slit lamps in each, an orange light bar along the brow.
- **The glacis has four facets** on a ridge that leans back, over a black splitter with a 45 degree chin.
- **The wings pitch 3 degrees nose down**, two facets each, with a swept front face.
- **The skirts carry a fin** at the back with a window in it, and a finned diffuser closes the tail.
- **Colours:** white, black, orange, a little red. Stage C's yellow and ice blue are gone; the only blue left is the OLED's light.

## The weak spots of the concept, and what was done

| Weak spot | Now |
| --- | --- |
| The visor hung on two M2 screws and its cheeks were free | Two arms reach back over the hull's roof beside the lidar: four M3 x 8 into inserts, three ribs front to back, and the cheeks' walls run up into the roof skin |
| Each wing was 199.9 mm on a 200 mm bed | 194.0 mm, tabs included. `part_length_max_mm = 195` is now a check for every part |
| The 200 mm skirts, 1.6 mm thick, would flex | A 3.5 mm flange round both arches, 5 mm ribs on the panel between them, four screws each instead of a flat plate. Stiffness is still not calculated |
| The right wing carried an empty whip socket | Only the left wing has the socket |
| **Not admitted:** the hull's feet and the wings' front tabs floated about 6 mm over the points they screw to | The feet stand on the frame's bosses and the tabs on the glacis' flange, and a check proves every screw |
| **Not admitted:** the plates on the right side were mirrored | Left and right plates are separate parts, both readable |

Still there: the camera's cradle shows between the glacis and the visor. The 20 degree tilt needs that gap.

## How it goes together

Ten steps, in the manual's [chapter E](../manual/README.md): hub caps, splitter, glacis, tail and diffuser, the optional voice,
hull, visor and collar, wings, skirts, whip and plates. Nothing of the frame is printed again: the shell uses the
chassis' two nose holes, the front posts' top inserts, two bosses beside the lidar tower, two blocks at the back of the upper deck and
the pilot holes in the wheels.

- The hull's two foot screws go in from above through holes in the roof that the visor's arms then cover.
- A wing is the battery door: two M3 screws, and the skirt comes off with it.
- The Jetson: visor, collar, hull. Six screws and then four.

## Numbers

| Rule | Asked | Vector |
| --- | --- | --- |
| Shell with both options and all screws | 305 g or less (15 % of 2033 g) | 303 g by the CAD, 296 g without the options |
| Shell to a spinning tyre | 4 mm | 6.7 mm |
| Under the lidar's scan plane | 4 mm | 7.7 mm (the whip's tip) |
| Over today's Jetson model | 15 mm | 15.3 mm |
| Jetson air in / out | 1257 mm2 (a 40 mm fan) | 2089 / 2889 mm2 |
| Camera view at 0, 10, 20 degrees | clear | clear |
| Batteries | out with only a wing off | up 26 mm, back 15 mm, out sideways |
| Longest part | 195 mm | 194.0 mm |
| Letter strokes | 0.8 mm | none thinner |
| Thread in the inserts | 4 mm | 4.0 mm (the wings' front screws) |
| Interference | none over 1 mm3 | none, with the voice and eye parts in place |
| Speaker's back cavity (optional) | 15 to 20 cm3 | 16.3 cm3 |

Three checks are new since stage B: every M3's shank runs free through its holes and ends in enough thread; a hex key
reaches every head with the parts of the earlier steps in place; no part is longer than 195 mm.

**The mass is close to its limit.** The CAD says 303 g. OrcaSlicer's own filament for the same parts plus 29 g of
hardware is also 303 g. Glue, the OLED, the speaker and their wires are not counted.

**The bare robot is probably heavier than the CAD says.** Slicing the frame's plates with 4 walls and 15 % infill gives
401 g for its PETG and PLA parts where the CAD's flat 35 % rule gives 201 g. The 2033 g, and the 305 g that follows from it, are estimates;
this shell was held to 305 g anyway. The drive margins should be worked out again from weighed parts.

## Printing

The ready OrcaSlicer files are listed in [PRINT.md](../../hardware/print/PRINT.md); they replaced the 15 plain plates that the first check
below sliced. The hub caps, plates and tags have two beds of their own, each with one pause at 1.6 mm, black PLA+ and then orange PLA+: PETG and PLA do not
bond, so both colours are PLA+.

- **Slicer, first check** (plain plates, since removed): OrcaSlicer 2.5.4's command line, a plain 220 x 220 x 240 mm profile, supports off. All 15 plates and all 47 shell
  parts slice, about 35 hours for the shell. Together with the layer check below it found four real faults that the CAD's own check had passed: the tip of the glacis' screw lugs, the visor's
  cheek walls, the whip's socket and a ledge on the wings' front tab all started in the air. All four were redrawn.
- **What it still says:** "floating regions" on the left wing, at some places on the bed and not at others with the same mesh. So
  `layercheck.py` cuts every shell part into the layers it is printed with, on its own, and looks for material that starts in the air. It finds none in any shell part
  (widest bridge 5.6 mm, the roof of a screw pocket in the splitter), and it does catch the camera cradle, its control. Watch
  the left wing's first 60 mm anyway.
- **The bare frame's `astra_cradle` needs supports**: two ledges, 13 and 9 mm deep. The frame was not in this stage; the manual and the print files now say so.

## Options

Nothing depends on either. Without them the shell is complete.

- **OLED eye:** a window and a pocket in the glacis for a 0.96 inch SSD1306 module, with a bezel; `eye_blank` closes the window.
  The firmware does not drive it.
- **Droid voice:** a sealed speaker box under the left wing, a buzzer ring and a knock-out grille in the tail, room for the PAM8403 under the upper deck.

## To measure or try on the bench, in this order

1. An M2 x 6 in a 1.6 mm hole in PETG and in PLA+, and an M3 insert in a 9 mm boss: 26 and 16 of them hold this shell.
2. Which M3 and M2 lengths the owned kits hold.
3. The real Orin Nano Super with its fan: height and connectors. There is 0.3 mm to spare over today's model.
4. The hull's fit over the lidar, its cable and the tower, and whether a ball-end key reaches the two foot screws.
5. The wings' front screws under the camera with the short arm of an L key.
6. The clearance of the visor at 20 degrees of tilt. The camera's top is 1.9 mm below it in the CAD, from a drawing of the camera.
7. The skirts by hand, then a drive with a finger's width of dirt: do the arches stay off the tyres?
8. The mass of every part, then the motor step test of doc 04 again.
9. The size of the OLED, the speaker, the buzzer and the amplifier, before printing their holders.

## Files

- `hardware/cad/shell/`: the parts (`hull`, `visor`, `nose`, `sides`, `tail`, `trim`, `marks`, `voice`), `fasteners.py`, `checks.py` with
  `proof.py`, `report.py`, `export.py`. All numbers are in `[shell]` of `params.toml`.
- `hardware/print/`: the ready print files ([PRINT.md](../../hardware/print/PRINT.md)) and their checks.
- `docs/design/work/shell-d/run.sh`: every colour picture (Blender), chapter E's steps included.
- The Pathfinder's parts, pictures and scripts are in the history at commit `752004e`.
