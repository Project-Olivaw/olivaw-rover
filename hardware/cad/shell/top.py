"""The carapace over the Jetson and the crown round the lidar.

Spines (white PETG, one per side): the carapace's side walls, leaning in 4 mm. A foot at the front
on an upper-deck boss (printed.SPINE_BOSSES), an insert at the back for the bulkhead screw, and
inserts along the top for the steps and the crown. The left spine has four slanted gills (the
Jetson's exhaust). The right one has one open window instead: the Jetson's connectors face right
and their plugs need the room `[measure]` with the Orin Nano Super.

Steps (white PLA+, three) and crown: hat-shaped plates whose side flaps fold down at 45 degrees
outside the spines. The gaps between the steps are the Jetson's air intake. The crown frames the
lidar's base; nothing here comes within 4 mm of the scan plane.

Light bar (black PETG, optional): two arms from the crown forward over the camera and a cross bar
with four yellow lenses; its risers share the crown's front screws."""
import cadquery as cq
from layout import SHELL_BOSS_H, SPINE_BOSSES, UP_Z1

from shell.geom import (CROWN_Z, SPINE, SPINE_Y0, SPINE_Y1, SPINE_Z0, STEP_TOP, STEPS_X, C, T, box, cut, fuse,
                        INSERT_L, insert_hole, mirror, vgroove,
                        poly, prism_xz, prism_yz, spine_v, spine_y)

FLAP = 6.0                      # the flaps drop this far, at 45 degrees
HALF_W = 49.6                   # half width of the steps' top plates: the flaps clear the spines by 0.2 mm or more
SPINE_FRONT = 72.0
CROWN_X = (-2.0, 70.0)
CROWN_CUT = (12.0, 30.5)        # the lidar's opening: from this x forwards, this half width
STEP_BOSS_X = [-14.0, -47.0, -97.0]   # step 3's boss sits behind the Jetson: 15 mm headroom over it
CROWN_BOSS_X = [20.0, 56.0]
BOSS_Y = 41.5                   # screw line of steps and crown, both sides
PANEL_Y = 35.0                  # the panel lines along the steps and the crown
PANEL_Z = 160.0                 # the spines' panel line, over the gills and the window
GILLS_X = [-80.0, -56.0, -32.0, -8.0]
WINDOW = (-95.0, 10.0, 154.0)   # right spine: x0, x1, top z of the connector window
FOOT = (SPINE_BOSSES[0][0] - 5.0, SPINE_BOSSES[0][0] + 5.0, 30.4)   # front foot on the deck boss: x0, x1, inner y
REAR_SCREW = (-101.0, 42.5, 145.0)
BAR = dict(x=(52.0, 100.0), y=(38.0, 46.0), z=(177.6, 183.6), front=94.0)
LENS = dict(y=(-32.0, -12.0, 12.0, 32.0), w=10.0, h=3.2, depth=1.6)


def _top_profile():
    """z of the spine's top edge along x (rear to front)."""
    s1, s2, s3 = STEP_TOP
    (a1, b1), (a2, b2), (a3, b3) = STEPS_X
    return [(SPINE_FRONT, CROWN_Z), (b1, CROWN_Z), (b1, s1 - C), (a1, s1 - C), (a1, s2 - C), (a2, s2 - C),
            (a2, s3 - C), (-101.0, s3 - C)]


def _boss(x, z0, z1):
    """A block on the left spine's inner face, x +-4, from z0 to z1, 6.5 mm deep."""
    zc = (z0 + z1) / 2
    yi = spine_y(zc) - T - 0.01
    return box(x - 4.0, x + 4.0, yi - 6.0, yi + 0.6, z0, z1)


def spine_left(window=False):
    pts = [(-101.0, SPINE_Z0)] + list(reversed(_top_profile())) + [(SPINE_FRONT, SPINE_Z0)]
    plate = poly(SPINE, [(x, spine_v(z)) for x, z in pts], T)
    plate = cq.Workplane().add(plate).faces(">Y").edges().chamfer(0.8).val()     # the outer face's edges
    s1, s2, s3 = STEP_TOP
    bosses = [_boss(STEP_BOSS_X[0], s1 - C - 9.0, s1 - C), _boss(STEP_BOSS_X[1], 164.2, s2 - C),
              _boss(STEP_BOSS_X[2], s3 - C - 9.0, s3 - C)]
    bosses += [_boss(x, CROWN_Z - 9.0, CROWN_Z) for x in CROWN_BOSS_X]
    rear = box(-101.0, -94.0, spine_y(145.0) - T - 6.5, spine_y(145.0) - T + 0.6, 139.0, 151.0)
    x0, x1, yi = FOOT
    fz = UP_Z1 + SHELL_BOSS_H
    foot = box(x0, x1, yi, spine_y(fz) - T + 0.6, fz, fz + 3.0)
    body = fuse([plate, *bosses, rear, foot])
    cuts = [insert_hole((x, BOSS_Y, z), (0, 0, -1)) for x, z in
            [(STEP_BOSS_X[0], s1 - C), (STEP_BOSS_X[1], s2 - C), (STEP_BOSS_X[2], s3 - C)]
            + [(x, CROWN_Z) for x in CROWN_BOSS_X]]
    cuts += [cq.Solid.makeCylinder(1.7, 4.0, cq.Vector(x, BOSS_Y, CROWN_Z - INSERT_L - 4.0 + 0.01)) for x in CROWN_BOSS_X]
    cuts.append(insert_hole(REAR_SCREW, (1, 0, 0)))                 # room under the crown inserts for M3 x 16
    cuts.append(cq.Solid.makeCylinder(1.7, 10.0, cq.Vector(*SPINE_BOSSES[0], fz - 1.0)))
    if window:
        wx0, wx1, wz = WINDOW
        cuts.append(box(wx0, wx1, 20.0, 60.0, SPINE_Z0 - 1.0, wz))
    else:
        for xc in GILLS_X:
            cuts.append(prism_xz([(xc - 10.0, 126.0), (xc + 2.0, 126.0), (xc + 10.0, 156.0), (xc - 2.0, 156.0)], 20.0, 60.0))
    zl = PANEL_Z                                                 # a panel line along the spine
    cuts.append(vgroove((-100.0, spine_y(zl), zl), (SPINE_FRONT - 1.0, spine_y(zl), zl), (0, 62.0, SPINE_Y0 - SPINE_Y1)))
    return cut(body, cuts)


def spine(side):
    """Left: gills. Right: the mirrored spine with the connector window."""
    return spine_left() if side > 0 else mirror(spine_left(window=True))


def _hat(zt, x0, x1):
    """A plate of half width HALF_W with 45 degree flaps, top face at zt, along x0..x1."""
    k = C * 0.7071
    half = [(HALF_W, zt), (HALF_W + FLAP, zt - FLAP), (HALF_W + FLAP - k, zt - FLAP - k), (HALF_W - 2 * k + C, zt - C)]
    prof = [(-y, z) for y, z in reversed(half)] + half
    return prism_yz(prof, x0, x1)


def step(i):
    """Step i (1 front .. 3 rear): two M3 x 8 into the spines' inserts, heads on top."""
    x0, x1 = STEPS_X[i - 1]
    zt = STEP_TOP[i - 1]
    holes = [cq.Solid.makeCylinder(1.7, 10.0, cq.Vector(STEP_BOSS_X[i - 1], s * BOSS_Y, zt - 5.0)) for s in (1, -1)]
    return cut(_hat(zt, x0, x1), holes + _panel_lines(zt, x0, x1))


def _panel_lines(zt, x0, x1):
    """Two panel lines along the top, over the spines' inner faces: the plates read as armour."""
    return [vgroove((x0 - 1.0, s * PANEL_Y, zt), (x1 + 1.0, s * PANEL_Y, zt), (0, 0, 1)) for s in (1, -1)]


def crown():
    """A hat like the steps with an opening for the lidar, open to the front, and a skirt 6 mm deep
    round the opening (it prints top face down, so the skirt rises from the bed)."""
    zt = CROWN_Z + C
    body = _hat(zt, *CROWN_X)
    cx, cy = CROWN_CUT
    z0 = CROWN_Z - 6.0
    skirt = [box(cx - 2.0, CROWN_X[1], cy, cy + 2.0, z0, zt), box(cx - 2.0, CROWN_X[1], -cy - 2.0, -cy, z0, zt),
             box(cx - 2.0, cx, -cy - 2.0, cy + 2.0, z0, zt)]
    body = fuse([body, *skirt])
    holes = [box(cx, CROWN_X[1] + 5.0, -cy, cy, z0 - 1.0, zt + 1.0)]
    holes += [cq.Solid.makeCylinder(1.7, 10.0, cq.Vector(x, s * BOSS_Y, CROWN_Z - 2.0)) for x in CROWN_BOSS_X for s in (1, -1)]
    return cut(body, holes + _panel_lines(zt, *CROWN_X))


def light_bar():
    """Arms, cross bar and risers; lens pockets in the front face; counterbores for two M3 x 16."""
    (x0, x1), (y0, y1), (z0, z1) = BAR["x"], BAR["y"], BAR["z"]
    parts = []
    for s in (1, -1):
        ya, yb = sorted((s * y0, s * y1))
        parts.append(box(x0, x1, ya, yb, z0, z1))
        parts.append(box(x0, x0 + 8.0, ya, yb, CROWN_Z + C, z0 + 0.01))
    parts.append(box(BAR["front"], x1, -y1, y1, z0, z1))
    body = fuse(parts)
    zc = (z0 + z1) / 2
    cuts = [box(x1 - LENS["depth"], x1 + 1.0, y - LENS["w"] / 2, y + LENS["w"] / 2, zc - LENS["h"] / 2, zc + LENS["h"] / 2)
            for y in LENS["y"]]
    for s in (1, -1):
        cuts.append(cq.Solid.makeCylinder(1.7, 20.0, cq.Vector(CROWN_BOSS_X[1], s * BOSS_Y, CROWN_Z)))
        cuts.append(cq.Solid.makeCylinder(3.3, 5.0, cq.Vector(CROWN_BOSS_X[1], s * BOSS_Y, z1 - 3.0)))
    return cut(body, cuts)


def lens(y):
    """One lens, pressed into its pocket: 0.2 mm smaller all round, 0.6 mm proud of the bar."""
    zc = sum(BAR["z"]) / 2
    x1 = BAR["x"][1]
    return box(x1 - LENS["depth"] + 0.01, x1 + 0.6, y - LENS["w"] / 2 + 0.2, y + LENS["w"] / 2 - 0.2,
               zc - LENS["h"] / 2 + 0.2, zc + LENS["h"] / 2 - 0.2)
