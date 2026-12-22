"""The hub cap: an orange disc on the outer face of today's wheel, held by three M2 countersunk
screws in pilot holes the wheel already has (printed_small.wheel, CAP_SCREWS). It clips to the rim,
never to the motor shaft (sk-rover-explorador). It prints back face down, the details up.

Drawn on the front left wheel like the wheel itself; build.py copies it to the other corners."""
import math

import cadquery as cq
from layout import AXLE_X, AXLE_Z, WHEEL_W, WHEEL_Y
from printed_small import CAP_SCREW_DEG, CAP_SCREW_R

from shell.geom import M2_HEAD, M2_HOLE, cut, fuse

CAP_R = 36.0                    # covers the rim's outer lip (36.5 mm radius) but for 0.5 mm
BACK = 1.6                      # disc on the wheel face
WINDOW = (10.5, 29.0)           # open between the spokes: an orange rim, the black cup behind
SPOKE_W, SPOKE_H = 3.2, 1.6     # spokes: width, height over the disc
HEX_AF, HEX_H = 17.0, 3.6       # centre boss across flats, height over the disc
SPOKES = 6
SCREW_R, SCREW_DEG = CAP_SCREW_R, CAP_SCREW_DEG
FACE_Y = WHEEL_Y + WHEEL_W / 2  # the wheel's outer face, left side


def cap_local():
    """The cap with its back face on z = 0 and its axis on z (print orientation)."""
    disc = cq.Workplane("XY").circle(CAP_R).extrude(BACK).edges(">Z").chamfer(0.8).val()
    win = cq.Workplane("XY").circle(WINDOW[1]).circle(WINDOW[0]).extrude(BACK + 2).translate((0, 0, -1)).val()
    spokes = []
    for i in range(SPOKES):
        a = 360.0 * i / SPOKES + 30.0
        bar = cq.Solid.makeBox(WINDOW[1] - 4.0, SPOKE_W, BACK + SPOKE_H, cq.Vector(4.0, -SPOKE_W / 2, 0))
        spokes.append(bar.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a))
    disc = disc.cut(win)
    hexa = cq.Workplane("XY").polygon(6, HEX_AF / math.cos(math.pi / 6)).extrude(HEX_H).translate((0, 0, BACK)).val()
    hexa = cq.Workplane().add(hexa).edges(">Z").chamfer(1.2).val()
    lip = cq.Workplane("XY").circle(CAP_R - 1.6).circle(WINDOW[1]).extrude(1.0).translate((0, 0, BACK)).val()
    body = fuse([disc, hexa, lip, *spokes])
    holes = [cq.Solid.makeCylinder(3.0, 3.0, cq.Vector(0, 0, BACK + HEX_H - 2.0))]    # a socket in the boss
    for a in SCREW_DEG:
        x, y = SCREW_R * math.cos(math.radians(a)), SCREW_R * math.sin(math.radians(a))
        holes.append(cq.Solid.makeCylinder(M2_HOLE / 2, BACK + 3, cq.Vector(x, y, -1)))
        h = (M2_HEAD - M2_HOLE) / 2 + 0.3
        holes.append(cq.Solid.makeCone(M2_HOLE / 2, M2_HEAD / 2 + 0.3, h, cq.Vector(x, y, BACK + 1.0 - h + 0.01)))
    return cut(body, holes)


def cap_location():
    """Local z -> robot +y (outwards on the left), local x -> robot x, local y -> robot -z: the
    screws at 90, 210 and 330 degrees land on the wheel's pilot holes (printed_small.CAP_SCREWS)."""
    from OCP.gp import gp_Trsf
    t = gp_Trsf()
    t.SetValues(1, 0, 0, AXLE_X, 0, 0, 1, FACE_Y, 0, -1, 0, AXLE_Z)
    return cq.Location(t)

