"""The trim: turbine hub caps (three M2 into the pilot holes of the frame's wheels) and the orange and red inlays that
are glued on. Left side drawn."""
import math

import cadquery as cq
from layout import AXLE_X, AXLE_Z, WHEEL_W, WHEEL_Y

from shell import hull, kit, sides
from shell.dims import INLAY, M2_HEAD, M2_HOLE, SWAP, WING

CAP_SCREW_R, CAP_SCREW_DEG = 33.0, (90.0, 210.0, 330.0)     # printed_small.py: the pilots in today's wheel
FACE_Y = WHEEL_Y + WHEEL_W / 2
CAP_R, RIM_IN, HUB_R = 35.0, 30.6, 9.0


def cap_plane(off=0.0):
    """The front left wheel's outer face: origin on the axle, normal out, local x = robot x, local y = robot -z."""
    return kit.plane((AXLE_X, FACE_Y + off, AXLE_Z), (0, 1, 0), (1, 0, 0))


def _blade(r0, r1, a, sweep, hw, hw1=None):
    """A swept bar from radius r0 to r1, half width hw (hw1 at the outer end)."""
    def at(r, ang, s, hw):
        t = math.radians(ang)
        return (r * math.cos(t) - s * hw * math.sin(t), r * math.sin(t) + s * hw * math.cos(t))
    hw1 = hw1 or hw
    return [at(r0, a, 1, hw), at(r0, a, -1, hw), at(r1, a + sweep, -1, hw1), at(r1, a + sweep, 1, hw1)]


def _polar(k, r=CAP_SCREW_R):
    a = math.radians(CAP_SCREW_DEG[k])
    return r * math.cos(a), r * math.sin(a)


def hub_cap():
    """(whole, black disc, orange rim, hub and blades): the pause is at swap_z_mm, where the orange begins."""
    pl, up = cap_plane(), cap_plane(SWAP)
    disc = kit.prism(kit.circle_pts(CAP_R, n=48), pl, SWAP)
    for i in range(9):
        disc = disc.cut(kit.prism(_blade(12.5, 29.0, 40.0 * i + 20.0, 24.0, 1.9, 6.6), cap_plane(-1.0), SWAP + 2))
    top = kit.prism(kit.circle_pts(CAP_R, n=48), up, 1.4, ch_top=0.6, holes=[kit.circle_pts(RIM_IN, n=48)])
    top = top.fuse(kit.prism(kit.hexagon(HUB_R, rot=30.0), up, 3.2, ch_top=1.0))
    top = top.fuse(*[kit.prism(_blade(7.5, 31.0, 40.0 * i, 24.0, 1.4), up, 1.4) for i in range(9)])
    top = top.cut(kit.prism(kit.hexagon(3.4, rot=30.0), up, 5.0))
    for k in range(3):
        c = up.toWorldCoords((*_polar(k), 0)).toTuple()
        top = top.cut(kit.cyl(c, (0, 1, 0), M2_HEAD + 1.0, 5))
        d = (M2_HEAD - M2_HOLE) / 2 + 0.3
        disc = disc.cut(kit.cyl((c[0], FACE_Y - 1, c[2]), (0, 1, 0), M2_HOLE, 5))
        disc = disc.cut(cq.Solid.makeCone(M2_HOLE / 2, M2_HEAD / 2 + 0.3, d, cq.Vector(c[0], FACE_Y + SWAP - d + 0.3, c[2]), cq.Vector(0, 1, 0)))
    disc, top = disc.clean(), top.clean()
    return disc.fuse(top).clean(), disc, top


def cap_screws():
    return [cap_plane(SWAP).toWorldCoords((*_polar(k), 0)).toTuple() for k in range(3)]


def _slash(pl, h, w, lean):
    """A bar w wide and h tall, its top leaning by `lean`."""
    return kit.prism([(-lean / 2 - w / 2, -h / 2), (-lean / 2 + w / 2, -h / 2), (lean / 2 + w / 2, h / 2), (lean / 2 - w / 2, h / 2)], pl, INLAY)


def hull_slash(x, w):
    """On the hull's left facet, leaning forward like the skirt's front edge."""
    p, n = hull.on_facet(1, x, 151.0)
    pl = kit.plane(p.toTuple(), n.toTuple(), (1, 0, 0))                # local y runs down the facet
    return _slash(pl, 20.0, w, 16.0), n


def wing_slash(x, w):
    """On the wing's outer facet, in line with the hull's."""
    return sides.pitched(_slash(sides.facet_plane(2, x, 105.6), 17.0, w, -14.0))


def wing_tip():
    """Red tip on the wing's raked front face."""
    n = cq.Vector(1, WING["front_sweep"], WING["front_rake"]).normalized()
    y, z = 105.0, WING["bottom_z_mm"] + 4.2
    x = WING["half_length_mm"] - WING["front_sweep"] * (y - WING["inner_mm"][0]) - WING["front_rake"] * (z - WING["bottom_z_mm"])
    pl = kit.plane((x, y, z), n.toTuple(), (-WING["front_sweep"], 1, 0))
    return sides.pitched(kit.prism([(-8.0, -2.2), (8.0, -2.2), (8.0, 0.6), (4.0, 2.6), (-8.0, 2.6)], pl, INLAY)), n
