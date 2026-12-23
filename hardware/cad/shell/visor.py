"""The visor: a black swept chevron over the camera, slit lamps in its cheeks. Two arms reach back over the
hull's roof beside the lidar and take four M3 into inserts in the roof; the stage C concept hung it on two M2.
Printed top down: the arms, the chevron and the cheeks all stand on one plane."""
import cadquery as cq

from shell import kit
from shell.dims import INLAY, M3_HEAD, M3_HOLE, SKIN, VISOR
from shell.hull import FX, roof_z

PT = kit.plane_through
BOT, TOP, NX, SW, HALF = (VISOR[k] for k in ("bottom_z_mm", "top_z_mm", "nose_x_mm", "sweep", "half_mm"))
X0 = FX + 0.2
BEVEL = 1.0                                 # slope of the front face above the brow line
CHEEK_X0 = 90.0
LAMPS_Z = (166.0, 160.5, 155.0)
ARMS = VISOR["arm_y_mm"]


def front_x(y):
    return NX - SW * abs(y)


def planes():
    k = VISOR["back_sweep"]
    s = [PT((0, 0, -1), (0, 0, BOT)), PT((0, 0, 1), (0, 0, TOP)), PT((-1, 0, 0), (X0, 0, 0))]
    s += [PT((0, sy, 0.25), (0, sy * HALF, BOT)) for sy in (1, -1)]
    s += [PT((1, sy * SW, 0), (NX, 0, 0)) for sy in (1, -1)]
    s += [PT((1, sy * SW, BEVEL), (NX, 0, BOT + 1.4)) for sy in (1, -1)]
    s += [PT((-1, sy * k, 0), (X0, sy * 42.0, 0)) for sy in (1, -1)]
    return s


def cheek_planes(sy, zt=BOT + 0.6):
    """A blade beside the camera's end: raked chin, its outer face leaning in towards the bottom."""
    return [PT((0, 0, 1), (0, 0, zt)), PT((0, 0, -1), (0, 0, VISOR["cheek_bottom_z_mm"])), PT((-1, 0, -0.12), (CHEEK_X0, 0, zt)),
            PT((0, -sy, 0), (0, sy * VISOR["cheek_in_mm"], 0)), PT((0, sy, -0.12), (0, sy * HALF, BOT)),
            PT((1, sy * SW, 0), (NX, 0, 0)), PT((1, sy * SW, -1.0), (front_x(HALF), sy * HALF, 152.0))]


def lamp(sy, z, grow=0.0, depth=SKIN):
    """A slit in the cheek's front face, or the inlay that fills it."""
    y = sy * (VISOR["cheek_in_mm"] + 4.0)
    n = cq.Vector(1, sy * SW, 0).normalized()
    pl = kit.plane((front_x(y), y, z), n.toTuple(), (-sy * SW, 1, 0))
    o = pl.toWorldCoords((0, 0, -depth))
    w, h = 2.7 + grow, 1.2 + grow
    return kit.prism([(-w, -h), (w, -h), (w, h), (-w, h)], kit.plane(o.toTuple(), n.toTuple(), pl.xDir.toTuple()), depth + (1.0 if grow else -0.2))


def seat_z():
    return TOP - 2.0


def visor():
    v = kit.hull_shell(planes(), SKIN, open_planes=(0,))
    solid = kit.hull(planes())
    for y in (-60.0, 0.0, 60.0):                                         # ribs front to back
        v = v.fuse(kit.box(60, 140, y - 0.6, y + 0.6, BOT + 1.0, TOP).intersect(solid))
    v = v.fuse(*[kit.hull_shell(cheek_planes(sy), SKIN, open_planes=(0, 1)) for sy in (1, -1)])
    up = kit.box(0, 200, -200, 200, BOT, TOP).intersect(solid)                  # the cheeks' walls start on the roof skin
    v = v.fuse(*[kit.hull_shell(cheek_planes(sy, TOP), SKIN, open_planes=(0, 1)).intersect(up) for sy in (1, -1)])
    y0, y1 = ARMS
    for sy in (1, -1):
        a, b = sorted((sy * y0, sy * y1))
        arm = kit.box(VISOR["arm_x0_mm"], X0 + SKIN, a, b, 160, TOP)
        cut_z = kit.xz_prism([(0, 150), (200, 150), (200, roof_z(200) + 0.02), (0, roof_z(0) + 0.02)], -100, 100)
        v = v.fuse(arm.cut(cut_z).cut(kit.box(FX, 200, -100, 100, 100, BOT)))
        gus = kit.xy_prism([(X0, a), (X0, b), (X0 + 18.0, (a + b) / 2)], BOT, TOP).intersect(solid)
        v = v.fuse(gus)                                                 # the arm's root runs on into the brow
    for x, y in VISOR["arm_screws_mm"]:
        for sy in (1, -1):
            v = v.cut(kit.cyl((x, sy * y, 150), (0, 0, 1), M3_HOLE, 60)).cut(kit.cyl((x, sy * y, seat_z()), (0, 0, 1), M3_HEAD + 0.7, 20))
    for sy in (1, -1):
        for z in LAMPS_Z:
            v = v.cut(lamp(sy, z, 0.15, 3.0))
    return v.clean()


def brow_strip():
    """Orange light bar on the left half of the chevron's sloped face."""
    n = cq.Vector(1, SW, BEVEL).normalized()
    y, z = 44.0, (BOT + 1.4 + TOP) / 2
    x = (n.dot(cq.Vector(NX, 0, BOT + 1.4)) - n.y * y - n.z * z) / n.x
    xd = cq.Vector(-SW, 1, 0).normalized()
    pl = kit.plane((x, y, z), n.toTuple(), xd.toTuple())
    if pl.yDir.z < 0:
        pl = kit.plane((x, y, z), n.toTuple(), (-xd).toTuple())
        return kit.prism([(38.0, -1.7), (34.6, 1.7), (-40.0, 1.7), (-36.6, -1.7)], pl, INLAY), n
    return kit.prism([(-38.0, -1.7), (-34.6, 1.7), (40.0, 1.7), (36.6, -1.7)], pl, INLAY), n

