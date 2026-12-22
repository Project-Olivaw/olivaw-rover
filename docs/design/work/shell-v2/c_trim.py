"""Concept C, CANOPY: the front fascia with the OLED eye and its sunrise, the tail frame, the petal hub
caps, the leaf antenna, the cable loops, tags and the livery inlays. Numbers are mm in the robot frame;
the left side is drawn.
"""
import math

import cadquery as cq

import base
import c_parts as cp
import kit

PT = kit.plane_through
# ---------------------------------------------------------------- the fascia
FASCIA_T, FASCIA_Y, FASCIA_CUT = 2.0, 70.0, 8.0
FASCIA = [(112.0, 54.0), (112.0, 104.0), (106.0, 110.0), (100.0, 110.0), (100.0, 108.0), (105.17, 108.0),
          (110.0, 103.17), (110.0, 54.0)]                # xz profile: the face, a 45 degree brow, a top lip
EYE_Z = 74.0
FRAME = 15.9                                             # eye frame's outer half size


def eye_plane():
    """On the fascia's face at the eye; local y down, so the module's pins point at the floor."""
    return kit.plane((112.0, 0.0, EYE_Z), (1, 0, 0), (0, -1, 0))


def _face(off=0.0):
    """The fascia's outer face, local x = robot y, local y = robot z."""
    return kit.plane((112.0 + off, 0.0, 0.0), (1, 0, 0), (0, 1, 0))


def _rays():
    """The sunrise: seven round-ended slots fanned over the eye, clear of the module's frame."""
    out = []
    for i in range(7):
        a = math.radians(20.0 + 140.0 * i / 6)
        c, s = math.cos(a), math.sin(a)
        r0 = 2.0 + FRAME / max(abs(c), abs(s))
        r1 = r0 + 7.5 + 1.5 * (i % 2 == 0)
        p0, p1 = (r0 * c, EYE_Z + r0 * s), (r1 * c, EYE_Z + r1 * s)
        n = (-s * 1.3, c * 1.3)
        pts = [(p0[0] + n[0], p0[1] + n[1]), (p1[0] + n[0], p1[1] + n[1]), (p1[0] - n[0], p1[1] - n[1]),
               (p0[0] - n[0], p0[1] - n[1])]
        out.append(kit.prism(pts, _face(-4.0), 6.0))
    return kit.union(*out)


def fascia():
    """White PLA+ fascia ahead of the chassis: a 2 mm face with plan corners cut, a 45 degree brow and a
    lip under the camera, the eye's window in a sunrise of slots, a channel frame behind the eye (the
    module slides in from the left), two tabs on the nose screws. Prints on its end: nothing overhangs."""
    f = kit.xz_prism(FASCIA, -FASCIA_Y, FASCIA_Y)
    for sy in (1, -1):
        f = f.intersect(kit.hull([PT((1, sy, 0), (112.0, sy * (FASCIA_Y - FASCIA_CUT), 0))]))
        f = f.fuse(kit.box(89.0, 110.1, sy * 41.0, sy * 53.0, 88.0, 90.4) if sy > 0 else kit.box(89.0, 110.1, -53.0, -41.0, 88.0, 90.4))
        f = f.cut(kit.cyl((93.0, sy * 47.0, 87.0), (0, 0, 1), 3.4, 5.0))
    # the eye's channel: top and bottom rails, a closed right side with a 45 degree back
    rails = kit.box(102.0, 110.1, -FRAME, FRAME + 0.0, EYE_Z - FRAME, EYE_Z + FRAME)
    side = kit.xy_prism([(110.1, -FRAME - 8.0), (110.1, -FRAME + 0.5), (102.0, -FRAME + 0.5), (102.0, -FRAME)],
                        EYE_Z - FRAME, EYE_Z + FRAME)
    f = kit.union(f, rails, side)
    pl = eye_plane()
    _, window, _, _ = base.oled(pl)
    gw, gh = base.OLED_BOARD[0] / 2 + 0.4, base.OLED_BOARD[1] / 2 + 0.4
    slot = kit.box(100.0, 112.0 - 1.2, -gw, FRAME + 2.0, EYE_Z - gh, EYE_Z + gh)
    f = f.cut(window).cut(slot).cut(_rays())
    return f.clean()


BUMPER = dict(y=56.0, z0=54.0, z1=63.0, t=2.4)


def bumper():
    """Black TPU kick strip on the fascia's foot, 2.4 mm, ends cut 45 degrees; printed face down."""
    b = BUMPER
    y, t = b["y"], b["t"]
    pts = [(-y, b["z0"]), (y, b["z0"]), (y, b["z1"]), (-y, b["z1"])]
    s = kit.prism(pts, _face(0.0), t)
    for sy in (1, -1):
        s = s.intersect(kit.hull([PT((1, sy, 0), (112.0, sy * y, 0))]))
    return s.clean()


def bumper_hazard(sy):
    pl = kit.plane((112.0 + BUMPER["t"], sy * 40.0, (BUMPER["z0"] + BUMPER["z1"]) / 2), (1, 0, 0), (0, 1, 0))
    return base.hazard(pl, 22.0, 7.0, t=0.8, stripe=2.0, cut=1.0)


def visor_sun():
    """Yellow sun on the visor's left wing, 0.8 mm (glued): a disc and twelve rays, one piece."""
    pl = kit.plane((82.0, 58.0, cp.VISOR_Z), (0, 0, 1), (1, 0, 0))
    return kit.prism(kit.star(12, 8.0, 13.0), pl, 0.8).fuse(kit.prism(kit.circle_pts(6.8, n=30), pl, 1.4, ch_top=0.5)).clean()


def tag(text, cap, origin, normal, xdir):
    """A black tag plate (1.6 mm, cut corners) with raised orange letters (0.6 mm, a pause), glued on.
    Returns (plate, letters, flat solid lying face up)."""
    pl = kit.plane(origin, normal, xdir)
    top = kit.plane((kit.V(*origin) + kit.V(*normal).normalized() * 1.6).toTuple(), normal, xdir)
    letters, w, h = base.stencil(text, cap, top, 0.6)
    hw, hh, c = w / 2 + 4.0, h / 2 + 3.0, 2.5
    plate = kit.prism([(-hw + c, -hh), (hw, -hh), (hw, hh - c), (hw - c, hh), (-hw, hh), (-hw, -hh + c)], pl, 1.6)
    base.note_text(text, cap)
    n = kit.V(*normal).normalized()
    return plate, letters, base.on_bed(plate.fuse(letters).clean(), (-n.x, -n.y, -n.z))


# ---------------------------------------------------------------- the tail
TAIL_EAR = (42.0, 66.0, 151.0)                           # ears: y from, y to, top
BUZZER = (-51.0, 132.0)                                  # y, z behind the right ear


def tail():
    """Black PETG tail frame behind the bulkhead: a bar on the two bulkhead blocks (M3 x 8 into their
    inserts) that the panniers' rear tabs and the flanks' ends bolt to, two ears, a window between them
    over the Jetson's connectors (the exhaust). A port for the buzzer in the right ear."""
    x0, x1 = cp.TAIL_X0, cp.TAIL_X1
    pts = [(-84.0, 95.0), (84.0, 95.0), (84.0, 120.0), (80.0, 124.0), (TAIL_EAR[1], 124.0),
           (TAIL_EAR[1], TAIL_EAR[2] - 4.0), (TAIL_EAR[1] - 4.0, TAIL_EAR[2]), (TAIL_EAR[0] + 4.0, TAIL_EAR[2]),
           (TAIL_EAR[0], TAIL_EAR[2] - 4.0), (TAIL_EAR[0], 124.0), (-TAIL_EAR[0], 124.0), (-TAIL_EAR[0], TAIL_EAR[2] - 4.0),
           (-TAIL_EAR[0] - 4.0, TAIL_EAR[2]), (-TAIL_EAR[1] + 4.0, TAIL_EAR[2]), (-TAIL_EAR[1], TAIL_EAR[2] - 4.0),
           (-TAIL_EAR[1], 124.0), (-80.0, 124.0), (-84.0, 120.0)]
    t = kit.yz_prism(pts, x0, x1)
    for y, z in ((16.0, 114.0), (-16.0, 114.0), (80.0, 115.0), (-80.0, 115.0), (58.0, 146.0), (-58.0, 146.0)):
        t = t.cut(kit.cyl((x0 - 1, y, z), (1, 0, 0), 3.4, 5.0))
    for k in range(3):
        t = t.cut(kit.cyl((x0 - 1, BUZZER[0] + 3.0 * (k - 1), BUZZER[1]), (1, 0, 0), 1.8, 5.0))
    return t.clean()


def tail_hazard(sy):
    pl = kit.plane((cp.TAIL_X0, sy * 74.0, 101.5), (-1, 0, 0), (0, -sy, 0))
    return base.hazard(pl, 14.0, 10.0)


def tail_lamp(sy):
    """Red PETG lamp lens on the tail's ear, 2.4 mm, a chamfered rectangle."""
    pl = kit.plane((cp.TAIL_X0, sy * 54.0, 138.0), (-1, 0, 0), (0, 1, 0))
    return kit.prism(kit.chamfered_rect(5.0, 7.0, 2.0), pl, 2.4, ch_top=0.8)


# ---------------------------------------------------------------- hub caps
def hub_cap():
    """Front left hub cap, orange PLA+: six petals round a hub, a vein groove down each, a raised
    seed boss with a hex socket; the three screws sit in alternate petals, countersunk."""
    pl = base.cap_plane()
    up = lambda h: kit.plane(pl.toWorldCoords((0, 0, h)).toTuple(), (0, 1, 0), (1, 0, 0))  # noqa: E731
    petals = []
    for i in range(6):
        a = 90.0 + 60.0 * i
        leaf = [(x + 8.0, y) for x, y in kit.leaf_pts(29.5, 17.0, 10)]
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        petals.append(kit.prism([(x * ca - y * sa, x * sa + y * ca) for x, y in leaf], pl, 2.0, ch_top=0.6))
    cap = kit.union(kit.prism(kit.circle_pts(15.0, n=36), pl, 2.0), *petals)
    boss = kit.prism(kit.circle_pts(10.0, n=36), up(2.0), 3.0, ch_top=1.2)
    cap = cap.fuse(boss)
    for i in range(6):
        a = math.radians(90.0 + 60.0 * i)
        if i % 2:                                        # veins on the petals without screws
            ca, sa = math.cos(a), math.sin(a)
            g = [(r * ca + d * -sa, r * sa + d * ca) for r, d in ((17.0, -0.6), (31.0, -0.6), (31.0, 0.6), (17.0, 0.6))]
            cap = cap.cut(kit.prism(g, up(1.4), 2.0))
    cap = cap.cut(kit.prism(kit.hexagon(3.5, rot=0.0), up(3.0), 4))
    for a in base.CAP_SCREW_DEG:
        x, y = base.CAP_SCREW_R * math.cos(math.radians(a)), base.CAP_SCREW_R * math.sin(math.radians(a))
        cap = cap.cut(kit.cyl(pl.toWorldCoords((x, y, -1)).toTuple(), (0, 1, 0), 2.4, 6))
        cap = cap.cut(kit.cyl(pl.toWorldCoords((x, y, 1.0)).toTuple(), (0, 1, 0), 4.4, 4))
    return cap.clean()


# ---------------------------------------------------------------- the leaf antenna
LEAF_TILT = 12.0                                         # degrees, leaning forward


def antenna():
    """Black TPU whip with a leaf at its top, one print lying on a flat: a hexagonal rod in the pannier's
    socket, the leaf flush with the rod's outer flat."""
    x, y, z0, z1 = cp.ANTENNA
    r = 2.5
    rod = kit.prism(kit.hexagon(r, x, y, 0.0), kit.plane((0, 0, z0), (0, 0, 1), (1, 0, 0)), z1 + 4.0 - z0)
    yf = y + r * math.sqrt(3) / 2
    leaf = kit.prism([(px, py) for px, py in kit.leaf_pts(22.0, 11.0, 12)],
                     kit.plane((x, yf - 1.6, z1), (0, 1, 0), (0, 0, 1)), 1.6)
    return rod.fuse(leaf.rotate(cq.Vector(x, 0, z1), cq.Vector(x, 1, z1), LEAF_TILT)).clean()


def antenna_tip():
    """Red PETG bead on the leaf's tip, glued: a small hexagonal bicone."""
    x, y, _, z1 = cp.ANTENNA
    a = math.radians(LEAF_TILT)
    c = kit.V(x + 20.0 * math.sin(a), 0, z1 + 20.0 * math.cos(a))
    yf = y + 2.5 * math.sqrt(3) / 2
    pl = kit.plane((c.x, yf - 2.4, c.z), (0, 1, 0), (1, 0, 0))
    return kit.prism(kit.hexagon(2.6, rot=30.0), pl, 3.2, ch_top=0.8, ch_bot=0.8)


# ---------------------------------------------------------------- livery
def sun_badge(x, slant):
    """Yellow sun on the pannier's outer face, 0.8 mm: a disc and twelve rays, one piece."""
    pl = cp.wall_plane(x, cp.BASKET["z0"], 0.0)
    pl = kit.plane(pl.toWorldCoords((0, slant, 0)).toTuple(), pl.zDir.toTuple(), pl.xDir.toTuple())
    return kit.prism(kit.star(12, 7.0, 11.0), pl, 0.8).fuse(kit.prism(kit.circle_pts(6.0, n=30), pl, 1.2, ch_top=0.4)).clean()


def pannier_band():
    """Orange band along the pannier's top edge, 0.8 mm on the outer face."""
    pl = cp.wall_plane(0.0, cp.BASKET["z0"], 0.0)
    slant = math.hypot(cp.BASKET["y_out1"] - cp.BASKET["y_out0"], cp.BASKET["z1"] - cp.BASKET["z0"])
    pts = [(-86.0, slant - 4.6), (84.0, slant - 4.6), (88.0, slant - 0.6), (-90.0, slant - 0.6)]
    return kit.prism(pts, pl, 0.8)


def pannier_tip():
    """Red PETG tip on the pannier's front corner facet, 1 mm."""
    b = cp.BASKET
    n = (1 / math.sqrt(2), 1 / math.sqrt(2), 0.0)
    y = 104.0
    pl = kit.plane((b["x"] + 100.0 - y, y, 106.0), n, (0, 0, 1))
    return kit.prism(kit.chamfered_rect(6.0, 2.4, 1.0), pl, 1.0)


def brim_strip():
    """Ice-blue strip on the visor's 45 degree brim over the camera, 0.8 mm."""
    x1 = cp.VISOR_X[1]
    pl = kit.plane((x1 + 2.5, 0.0, cp.VISOR_Z - 3.5), (1 / math.sqrt(2), 0, 1 / math.sqrt(2)), (0, 1, 0))
    return kit.prism(kit.chamfered_rect(60.0, 1.3, 1.0), pl, 0.8)


def cable(sy):
    """Split-loom loop from the solar panel's rear corner down into the tail window (bought)."""
    ctrl = [(-100.0, sy * 50.0, 172.5), (-108.0, sy * 52.0, 166.0), (-109.0, sy * 50.0, 154.0), (-104.0, sy * 40.0, 140.0),
            (-97.0, sy * 32.0, 132.0)]
    return kit.sleeve(ctrl, 6.0)
