"""The rear: a bulkhead (white PETG, 2.4 mm) that closes the back and ties the shell together, and the
antenna mast on the left rear shoulder (black PETG, a yellow tip).

Bulkhead: two lips hook under the chassis' rear edge, two M3 x 10 go from behind into the upper
deck's rear blocks (printed.BULK_BLOCKS), and four more hold the spines and the side rails. Holes
let the power switches through, three slots let the Jetson's air out, a honeycomb over the rear
motor driver, yellow chevron inlays beside the switches, the model plate on the back. It prints back face down; lips and nothing else rise from it."""
import cadquery as cq
from layout import BULK_BLOCKS, CH_Z0, SWITCH_Y, SWITCH_Z, UP_Z0

from shell import livery
from shell.geom import BULK_X0, BULK_X1, MAST_XY, SH_IN, SH_OUT, box, cut, fuse, spine_y, vgroove
from shell.marks import MODEL_ZC, model_plate
from shell.sides import RAIL_SCREW
from shell.top import REAR_SCREW
from shell.voice import buzzer_grille, buzzer_ring

THICK = BULK_X1 - BULK_X0
TOP_Z = 166.0
DECK_SCREWS = [(y, UP_Z0 + 4.0) for y in BULK_BLOCKS]   # (y, z) into the upper deck's rear blocks
LIPS = [(4.0, 18.0), (-18.0, -4.0)]
SWITCH_HOLE = 25.0
SLOTS = [128.0, 137.0, 146.0]                         # bottoms of the three exhaust slots, 60 x 6 mm
MAST_D, MAST_TOP, TIP_H = 6.0, 177.0, 6.5
PANEL_LINES = [(-74.0, 74.0, 90.0), (-44.0, 44.0, 122.0)]   # (y0, y1, z): over the grille, under the slots


def outline():
    """(y, z) of the bulkhead, left half then mirrored: narrow between the rear tyres, wide over
    them (the fender line), then the carapace."""
    half = [(73.0, CH_Z0 - 4.0), (75.5, CH_Z0 - 1.5), (75.5, 82.0), (SH_OUT[0], 88.0), SH_OUT,
            (SH_IN[0], SH_IN[1]), (spine_y(TOP_Z), TOP_Z)]
    return [(-y, z) for y, z in reversed(half)] + half


def bulkhead():
    pts = outline()
    w = cq.Wire.makePolygon([cq.Vector(BULK_X0, y, z) for y, z in pts], close=True)
    plate = cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(THICK, 0, 0))
    plate = cq.Workplane().add(plate).faces("<X").edges().chamfer(0.8).val()     # the back face's edges
    lips = [box(BULK_X1 - 0.01, -92.0, y0, y1, CH_Z0 - 4.0, CH_Z0 - 0.2) for y0, y1 in LIPS]
    body = fuse([plate, *lips, buzzer_ring()])
    cuts = buzzer_grille()                                     # knock-outs: a 0.4 mm skin on the back face
    for s in (1, -1):
        cuts.append(cq.Solid.makeCylinder(SWITCH_HOLE / 2, 10.0, cq.Vector(BULK_X0 - 1, s * SWITCH_Y, SWITCH_Z), cq.Vector(1, 0, 0)))
    for z in SLOTS:
        cuts.append(box(BULK_X0 - 1, BULK_X1 + 1, -30.0, 30.0, z, z + 6.0))
    for y0, y1, z in PANEL_LINES:
        cuts.append(vgroove((BULK_X0, y0, z), (BULK_X0, y1, z), (-1, 0, 0)))
    cuts += livery.bulkhead_cuts()                             # honeycomb over the rear driver, chevron pockets
    holes = list(DECK_SCREWS) + [(s * RAIL_SCREW[1], RAIL_SCREW[2]) for s in (1, -1)] + \
        [(s * REAR_SCREW[1], REAR_SCREW[2]) for s in (1, -1)]
    for y, z in holes:
        cuts.append(cq.Solid.makeCylinder(1.7, 10.0, cq.Vector(BULK_X0 - 1, y, z), cq.Vector(1, 0, 0)))
    _, _, info = model_plate()
    sx = info["length"] / 2 - 4.5
    for y in (sx, -sx):                                        # model plate: M2 x 6 pilots, through
        cuts.append(cq.Solid.makeCylinder(0.8, THICK + 0.02, cq.Vector(BULK_X0 - 0.01, y, MODEL_ZC), cq.Vector(1, 0, 0)))
    return cut(body, cuts)


def mast():
    """A round mast with one flat (it prints lying on the flat), from the socket's bottom up."""
    x, y = MAST_XY
    z0 = 101.5
    rod = cq.Solid.makeCylinder(MAST_D / 2, MAST_TOP - z0, cq.Vector(x, y, z0))
    flat = box(x - 5, x + 5, y - 5, y - MAST_D / 2 + 0.4, z0 - 1, MAST_TOP + 1)
    return rod.cut(flat).clean()


def mast_tip():
    """A beacon on the mast's top: a chamfered cylinder, the mast's end in a 4 mm socket."""
    x, y = MAST_XY
    z0 = MAST_TOP - 4.0
    body = cq.Workplane("XY").circle(4.5).extrude(TIP_H + 4.0).edges(">Z").chamfer(2.0).val()
    body = body.cut(cq.Solid.makeCylinder(MAST_D / 2 + 0.15, 4.0, cq.Vector(0, 0, -0.01)))
    return body.moved(cq.Location(cq.Vector(x, y, z0))).clean()
