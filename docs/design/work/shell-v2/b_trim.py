"""Concept B, VECTOR: the wedge nose (white glacis with the OLED eye, black TPU splitter), the turbine hub
caps, the twin whips, the livery inlays and the speaker box in the left wing. mm, robot frame, left drawn.
"""
import math

import base
import b_parts as bp
import kit

PT = kit.plane_through
GLACIS_T = 1.6
R0, R1 = (134.0, 0.0, 52.4), (108.0, 0.0, 114.0)    # the nose ridge, bottom and top
CORNER = (116.0, 72.0, 52.4)


def facet_normal(sy):
    a = kit.V(R1[0] - R0[0], 0, R1[2] - R0[2])
    b = kit.V(CORNER[0] - R0[0], sy * CORNER[1], CORNER[2] - R0[2])
    n = a.cross(b) if sy < 0 else b.cross(a)
    return n.normalized()


def glacis_planes():
    s = [PT((-1, 0, 0), (100.2, 0, 0)), PT((0, 0, -1), (0, 0, 52.4)), PT((0, 0, 1), (0, 0, 114.0))]
    s += [PT((0, sy, 0), (0, sy * 72.0, 0)) for sy in (1, -1)]
    s += [(facet_normal(sy).toTuple(), facet_normal(sy).dot(kit.V(*R0))) for sy in (1, -1)]
    return s


def on_facet(sy, y, z):
    """The point of a glacis facet's outer face at (y, z)."""
    n = facet_normal(sy)
    d = n.dot(kit.V(*R0))
    return ((d - n.y * y - n.z * z) / n.x, y, z)


def eye_plane():
    n = facet_normal(1)
    x_dir = kit.V(n.y, -n.x, 0).normalized()                 # local y runs down the facet: pins at the bottom
    return kit.plane(on_facet(1, 22.0, 90.0), n.toTuple(), x_dir.toTuple())


def glacis():
    """White PLA+ wedge under the camera: two facets meeting on a sharp ridge, open at the back, the
    bottom and the top (the camera covers it); the OLED eye in the left facet, a hex grille over the
    front driver in the right one. Prints bottom down; nothing looks down."""
    g = kit.hull_shell(glacis_planes(), GLACIS_T, open_planes=(0, 1, 2))
    pl = eye_plane()
    _, window, _, _ = base.oled(pl)
    g = g.cut(window).cut(base.oled_pocket(pl, 6.0))
    n = facet_normal(-1)
    o = kit.V(*on_facet(-1, -30.0, 96.0))
    grille = kit.hex_field(kit.plane(o.toTuple(), (-n).toTuple(), kit.V(-n.y, n.x, 0).normalized().toTuple()), 0.0, 0.0, 30.0, 28.0,
                           5.6, 1.5, GLACIS_T + 2)
    g = g.cut(grille)
    for sy in (1, -1):
        g = g.cut(kit.cyl((110.0, sy * 44.0, 40.0), (0, 0, 1), 3.4, 20))
    return g.clean()


def facet_inlay(sy, y, z, pts, t=1.0):
    """A t mm inlay on a glacis facet's outer face, polygon `pts` in the facet (x along the facet's
    horizontal, y up the slope)."""
    n = facet_normal(sy)
    xd = kit.V(-n.y, n.x, 0).normalized() * (sy * -1 if sy < 0 else 1)
    return kit.prism(pts, kit.plane(on_facet(sy, y, z), n.toTuple(), xd.toTuple()), t)


def glacis_slash():
    return facet_inlay(1, 44.0, 68.0, [(-14.0, -7.0), (-6.0, -7.0), (12.0, 9.0), (4.0, 9.0)])


SPLIT = [(99.6, -56.0), (121.0, -56.0), (140.0, 0.0), (121.0, 56.0), (99.6, 56.0)]


def splitter():
    """Black TPU chevron splitter: a tray open at the top (the glacis stands on its rim) and a 47 degree
    wedge tongue under the chassis (two M3 x 12 into nuts on the frame's nose holes)."""
    outer = kit.xy_prism(SPLIT, 36.0, 52.2)
    inner = kit.xy_prism(kit.offset_poly(SPLIT, -2.4), 38.4, 60.0)
    s = outer.cut(inner)
    tongue = kit.xz_prism([(99.9, 36.0), (99.9, 53.8), (88.0, 53.8), (88.0, 48.4)], -50.0, 50.0)
    s = s.fuse(tongue)
    for x, y in base.NOSE_SCREWS:
        s = s.cut(kit.cyl((x, y, 30.0), (0, 0, 1), 3.4, 30))
    for sy in (1, -1):
        s = s.cut(kit.cyl((110.0, sy * 44.0, 38.0), (0, 0, 1), 3.4, 20))
    return s.clean()


def splitter_hazard(sy):
    (x0, y0), (x1, y1) = (140.0, 0.0), (121.0, sy * 56.0)
    L = math.hypot(x1 - x0, y1 - y0)
    d = ((x1 - x0) / L, (y1 - y0) / L, 0.0)
    n = (d[1] * sy, -d[0] * sy, 0.0) if sy > 0 else (-d[1], d[0], 0.0)
    if n[0] < 0:
        n = (-n[0], -n[1], 0.0)
    mid = ((x0 + x1) / 2, (y0 + y1) / 2, 44.0)
    return base.hazard(kit.plane(mid, n, d), 26.0, 10.0, t=0.8, stripe=2.4)


def hub_cap():
    """Turbine cap: a black disc with nine slot windows, a hex hub and a rim; nine swept blades stand
    1.4 mm proud and print in orange from the pause. Returns (cap, black disc, orange rim, hub and blades)."""
    pl = base.cap_plane()
    up = lambda z: kit.plane(pl.toWorldCoords((0, 0, z)).toTuple(), (0, 1, 0), (1, 0, 0))  # noqa: E731
    disc = kit.prism(kit.circle_pts(35.0, n=48), pl, 1.6)
    rim = kit.prism(kit.circle_pts(35.0, n=48), up(1.6), 1.4, ch_top=0.6, holes=[kit.circle_pts(31.0, n=48)])
    hub = kit.prism(kit.hexagon(8.5, rot=30.0), up(1.6), 3.2, ch_top=1.0)
    body = kit.union(disc, rim, hub)
    for i in range(9):
        a = 40.0 * i + 20.0
        body = body.cut(kit.prism(_swept(13.0, 27.0, a, 22.0, 1.5), up(-1.0), 5.0))
    body = body.cut(kit.prism(kit.hexagon(3.0, rot=30.0), up(2.0), 4.0))
    for a in base.CAP_SCREW_DEG:
        x, y = base.CAP_SCREW_R * math.cos(math.radians(a)), base.CAP_SCREW_R * math.sin(math.radians(a))
        body = body.cut(kit.cyl(pl.toWorldCoords((x, y, -1)).toTuple(), (0, 1, 0), 2.4, 6))
        body = body.cut(kit.cyl(pl.toWorldCoords((x, y, 1.6)).toTuple(), (0, 1, 0), 4.4, 4))
    blades = kit.union(*[kit.prism(_swept(9.5, 30.5, 40.0 * i, 22.0, 1.3), up(1.6 - 0.01), 1.41) for i in range(9)])
    blades = blades.cut(kit.prism(kit.hexagon(8.5, rot=30.0), up(1.0), 5.0))
    top = kit.union(rim, hub, blades).cut(kit.prism(kit.hexagon(3.0, rot=30.0), up(2.0), 4.0)).intersect(body.fuse(blades))
    return body.fuse(blades).clean(), body.cut(kit.box(-500, 500, base.WHEEL_FACE_Y + 1.6, 500, -500, 500)).clean(), top.clean()


def _swept(r0, r1, a, sweep, hw):
    """A blade from radius r0 at angle a to r1 at a + sweep, half-width hw."""
    def at(r, ang, s):
        t = math.radians(ang)
        return (r * math.cos(t) - s * hw * math.sin(t), r * math.sin(t) + s * hw * math.cos(t))
    return [at(r0, a, 1), at(r0, a, -1), at(r1, a + sweep, -1), at(r1, a + sweep, 1)]


MAST_TOP = 176.0


def mast():
    x, y = bp.MAST_AT
    z0 = bp.wing_z(y) - 4.0
    return kit.prism(kit.hexagon(2.6, x, y, 0.0), kit.plane((0, 0, z0), (0, 0, 1), (1, 0, 0)), MAST_TOP - z0)


def mast_tip():
    x, y = bp.MAST_AT
    z0 = MAST_TOP - 3.0
    low = kit.loft([(z0, kit.hexagon(2.0, x, y, 0.0)), (z0 + 3.0, kit.hexagon(4.0, x, y, 0.0))])
    up = kit.loft([(z0 + 3.0, kit.hexagon(4.0, x, y, 0.0)), (z0 + 5.0, kit.hexagon(4.0, x, y, 0.0)), (z0 + 8.0, kit.hexagon(1.0, x, y, 0.0))])
    return kit.union(low, up).cut(kit.prism(kit.hexagon(2.75, x, y, 0.0), kit.plane((0, 0, z0 - 1), (0, 0, 1), (1, 0, 0)), 4.0))


def wing_plane(x, y, off=0.0):
    n = bp.wing_normal()
    o = kit.V(x, y, bp.wing_z(y)) + n * off
    return kit.plane(o.toTuple(), n.toTuple(), (1, 0, 0)), n


def wing_slash(k):
    """Orange slashes on the wing's facet, near the front: k = 0 the wide one, 1 the thin one."""
    pl, _ = wing_plane(38.0 + 16.0 * k, 90.0)
    w = 9.0 if k == 0 else 4.0
    pts = [(-16.0, -19.0), (-16.0 + w, -19.0), (14.0 + w, 19.0), (14.0, 19.0)]
    return kit.prism(pts, pl, 1.0)


def wing_tip():
    """Red tip on the wing's raked front face, at its outer corner."""
    n = kit.V(1, 0, 0.55).normalized()
    pl = kit.plane((bp.WING_X - 0.55 * 3.0 + 0.0, 108.0, bp.WING_BOT + 3.0), n.toTuple(), (0, 1, 0))
    return kit.prism([(-4.0, -2.4), (4.0, -2.4), (4.0, 2.0), (0.0, 2.6), (-4.0, 2.0)], pl, 1.0)


def visor_strip():
    """Ice-blue light strip on the visor's left chevron facet."""
    n = kit.V(1, 0.16, 0.9).normalized()
    z = 177.8
    y = 40.0
    x = (n.dot(kit.V(121.0, 0, 175.6)) - n.y * y - n.z * z) / n.x
    xd = kit.V(-0.16, 1, 0).normalized()
    return kit.prism(kit.chamfered_rect(24.0, 1.2, 0.9), kit.plane((x, y, z), n.toTuple(), xd.toTuple()), 0.8)


SPK = dict(w=30.0, h=32.0, d=24.0)


def voice_plane():
    """Under the left wing's facet, at its rear: the box seals on the facet's underside (foam tape)."""
    n = bp.wing_normal()
    x, y = bp.SPK_AT
    o = kit.V(x, y, bp.wing_z(y)) - n * (bp.SKIN + 0.5)
    return kit.plane(o.toTuple(), (-n).toTuple(), (1, 0, 0))
