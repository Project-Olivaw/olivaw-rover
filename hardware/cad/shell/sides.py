"""The sides: low white armour over the wheels (the battery doors) pitched nose down, each carrying a black skirt
with octagonal arches, a flange round them, ribs on the panel between, and a fin at the back; the whip antenna.
The wing is drawn level and pitched as one body; its two tabs to the frame are added in place. Left side drawn."""
import math

import cadquery as cq
from layout import AXLE_X, AXLE_Z, POSTS

from shell import kit
from shell.dims import INSERT_D, INSERT_L, M2_HEAD, M2_HOLE, M2_PILOT, M3_HOLE, NOSE, SKIN, SKIRT, TAIL, WALL, WING
from shell.hull import TAIL_X1

PT, V = kit.plane_through, cq.Vector
XW = WING["half_length_mm"]
(YI, ZI), (YC, ZC), (YO, ZO), ZB = WING["inner_mm"], WING["crease_mm"], WING["outer_mm"], WING["bottom_z_mm"]
PIVOT = V(0, 0, 110.0)
TAB_Z = NOSE["top_z_mm"] + 0.1              # the front tab lies on the glacis flange, on the front post
TAB_T = 2.3                                 # leaves the M3 x 12 the same 4 mm of thread the bare robot's M3 x 8 has
MAST = (WING["mast_x_mm"], WING["mast_y_mm"])
SY0, ST = YO, SKIRT["thickness_mm"]
SKIRT_Z = 98.0                              # height of the skirt's screws, before the pitch


def pitched(s):
    return s.rotate(PIVOT, PIVOT + V(0, 1, 0), WING["pitch_deg"])


def pitched_point(p):
    return cq.Vertex.makeVertex(*p).rotate(PIVOT, PIVOT + V(0, 1, 0), WING["pitch_deg"]).Center().toTuple()


def pitched_vec(v):
    a, b = pitched_point((0, 0, 0)), pitched_point(v.toTuple())
    return V(*b) - V(*a)


def planes():
    n1, n2 = facet_normal(1), facet_normal(2)
    fr, fs = WING["front_rake"], WING["front_sweep"]
    return [PT((0, -1, 0), (0, YI, 0)), PT((0, 0, -1), (0, 0, ZB)), PT(n1.toTuple(), (0, YI, ZI)), PT(n2.toTuple(), (0, YO, ZO)),
            PT((0, 1, 0), (0, YO, 0)), PT((1, fs, fr), (XW, YI, ZB)), PT((-1, 0, 0), (-XW, 0, 0)),
            PT((-1, 0.5, 0.4), (-XW, 100.0, ZO))]


def facet_normal(k):
    (y0, z0), (y1, z1) = ((YI, ZI), (YC, ZC)) if k == 1 else ((YC, ZC), (YO, ZO))
    return V(0, z0 - z1, y1 - y0).normalized()


def wing_z(y):
    return ZI - (y - YI) * (ZI - ZC) / (YC - YI) if y < YC else ZC - (y - YC) * (ZC - ZO) / (YO - YC)


def facet_plane(k, x, y, off=0.0):
    """Plane on the level wing's facet k at (x, y): local x forward, y towards the hull."""
    n = facet_normal(k)
    return kit.plane((V(x, y, wing_z(y)) + n * off).toTuple(), n.toTuple(), (1, 0, 0))


def mast_axis():
    a = math.radians(WING["mast_lean_deg"])
    return V(-math.sin(a), 0, math.cos(a))


def mast_side():
    """Out of one flat of the whip, across its axis: it prints lying on that flat."""
    a = mast_axis()
    return pitched_vec(V(a.z, 0, -a.x))


def mast_plane(d):
    """Plane across the mast, d along it from the wing's surface (level frame)."""
    x, y = MAST
    a = mast_axis()
    return kit.plane((V(x, y, wing_z(y)) + a * d).toTuple(), a.toTuple(), (a.z, 0, -a.x))


def wing(left):
    """The battery door. Only the left one has the whip's socket and the speaker's knock-out port."""
    from shell import voice
    wp = planes()
    solid = kit.hull(wp)
    w = kit.hull_shell(wp, SKIN, open_planes=(0, 1))
    for x in WING["skirt_screws_x_mm"]:
        b = kit.box(x - 3.5, x + 3.5, YO - 6.5, YO - 0.5, ZB, ZB + 6.5).intersect(solid)
        w = w.fuse(b).cut(kit.cyl((x, YO + 1, SKIRT_Z), (0, -1, 0), M2_PILOT, 7.0))
    for x in (-32.0, 32.0):                                              # two frames stiffen the long skin
        rib = kit.box(x - 0.6, x + 0.6, YI, YO, ZB, ZI).cut(kit.hull(kit.hull_grow(wp, -5.0, keep=(0, 1))).fuse(kit.box(x - 5, x + 5, 0, YO - 5, 0, ZB + 0.01)))
        w = w.fuse(rib.intersect(solid))
    if left:
        socket = [(-5.2, 3.0), (-5.2, -3.0), (0.0, -6.0), (5.2, -3.0), (5.2, 3.0), (0.0, 8.2)]      # its ridge starts the print at 45 degrees
        web = kit.prism([(-0.8, 0.0), (0.8, 0.0), (0.8, 13.0), (-0.8, 13.0)], mast_plane(-11.0), 14.0).intersect(solid)     # up from the outer wall
        w = w.fuse(web).fuse(kit.prism(socket, mast_plane(-11.0), 14.0).intersect(kit.hull(kit.hull_grow(wp, 2.4))))
        w = w.cut(kit.prism(kit.hexagon(2.75, rot=30.0), mast_plane(-9.4), 30.0)).cut(voice.port_knockout())
    w = pitched(w)
    (px, py), hy, hz = POSTS[0], *TAIL["wing_screw_mm"]
    z = TAB_Z
    tab = kit.yz_prism([(29.6, z), (40.6, z), (77.0, 108.5), (80.5, 112.0), (62.0, z + 1.2),
                        (45.0, z + TAB_T + 0.6), (41.6, z + TAB_T), (29.6, z + TAB_T)], 60.0, px + 3.5)
    plan = [(px - 8.5, 29.0), (px + 3.5, 29.0), (px + 3.5, 41.0), (81.0, 66.0), (76.0, 80.0), (67.0, 80.0), (67.0, 64.0), (px - 8.5, 40.0)]
    w_ = cq.Wire.makePolygon([V(x, y, 100.0) for x, y in plan], close=True)
    tab = tab.intersect(cq.Solid.extrudeLinear(cq.Face.makeFromWires(w_), V(0, 0, 30)))
    climb = [(0, 0), (YI + 1, 0), (YI + 1, ZI - 1.2), (0, ZI + YI - 0.2)]                    # past the wing's edge, at 45 degrees
    above = kit.hull(kit.hull_grow(wp, 0.0)).fuse(kit.yz_prism(climb, -200, 200))
    r = M3_HOLE / 2
    peak = [(px - 0.7 * r, py - 0.7 * r), (px, py - 1.42 * r), (px + 0.7 * r, py - 0.7 * r), (px, py)]                # a drop, point up as it prints
    w = w.fuse(tab.intersect(pitched(above))).cut(kit.cyl((px, py, z - 3), (0, 0, 1), M3_HOLE, 20)).cut(kit.xy_prism(peak[::-1], z - 3, z + 10))
    block = kit.yz_prism([(63.0, 111.0), (68.2, 111.0), (80.6, 123.4), (63.0, 123.4)], TAIL_X1 + 0.02, TAIL_X1 + 8.4)
    grow = [PT((-1, 1, 0), (-93.6, 77.0, 0)), PT((1, 0, 0), (0, 0, 0)), PT((-1, 0, 0), (-120, 0, 0)),      # behind the wing it grows
            PT((0, -1, 0), (0, 0, 0)), PT((0, 0, 1), (0, 0, 200)), PT((0, 0, -1), (0, 0, 0))]               # out of the end wall at 45 degrees
    block = block.intersect(kit.hull(grow))
    under = pitched(kit.hull([(n, d + (300.0 if i in (0, 1, 6, 7) else 0.0)) for i, (n, d) in enumerate(wp)]))
    w = w.fuse(block.intersect(under)).cut(kit.cyl((TAIL_X1 - 1, hy, hz), (1, 0, 0), INSERT_D, INSERT_L + 1))
    return w.clean()


# ---------------------------------------------------------------- the skirt
def outline():
    zb, ft = SKIRT["bottom_z_mm"], SKIRT["fin_top_z_mm"]
    top = lambda x: ZO + 1.2 - x * math.tan(math.radians(WING["pitch_deg"]))  # noqa: E731 - along the wing's edge
    return [(-91.0, zb), (91.0, zb), (97.0, 62.0), (97.0, 80.0), (80.0, top(80.0) - 2.0), (77.0, top(77.0)), (-58.0, top(-58.0)),
            (-84.0, ft), (-97.0, ft), (-91.0, top(-91.0)), (-97.0, 82.0), (-97.0, 62.0)]


def _arch(x, r, y0, y1):
    return kit.xz_prism(kit.chamfered_rect(r, r, r * (2 - math.sqrt(2)), x, AXLE_Z), y0, y1)


def _flat(pts, y0, y1):
    """xz polygon (may be concave) extruded from y0 to y1."""
    w = cq.Wire.makePolygon([V(x, y0, z) for x, z in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), V(0, y1 - y0, 0))


def skirt():
    """1.6 mm black PETG, 8 mm outside the tyres. Printed outer face down, so the flange and the ribs stand up."""
    pts, a, ret, rib = outline(), SKIRT["arch_mm"], SKIRT["return_mm"], SKIRT["rib_mm"]
    plate = _flat(pts, SY0, SY0 + ST)
    flange = [_arch(x, a + WALL, SY0 - ret, SY0 + 0.1) for x in (AXLE_X, -AXLE_X)]
    zone = _flat(pts, SY0 - 10, SY0 + 10)
    bars = [kit.box(-30, 30, SY0 - rib, SY0 + 0.1, 54.0, 55.6), kit.box(-14, 14, SY0 - rib, SY0 + 0.1, 86.5, 88.1)]
    bars += [kit.box(x - 0.8, x + 0.8, SY0 - rib, SY0 + 0.1, 54.0, 88.0) for x in (-18.0, 18.0)]
    s = plate.fuse(*[f.intersect(zone) for f in flange], *[b.intersect(zone) for b in bars])
    for x in (AXLE_X, -AXLE_X):
        s = s.cut(_arch(x, a, SY0 - 12, SY0 + 5))
    out = kit.plane((0, SY0 + ST, 0), (0, -1, 0), (1, 0, 0))
    s = s.cut(kit.slot_field(out, 0.0, 68.0, 5, 6.0, 16.0, 2.6, ST, along_x=False))
    s = s.cut(_flat([(-79.0, 116.0), (-86.5, 126.5), (-91.5, 126.5), (-87.5, 116.0)], SY0 - 1, SY0 + 5))    # a window in the fin
    for p, n in skirt_seats():
        s = s.cut(countersink(p, n))
    return s.clean()


def skirt_seats():
    """[(seat on the outer face, out)] of the four screws into the wing."""
    pts = [pitched_point((x, SY0 + ST, SKIRT_Z)) for x in WING["skirt_screws_x_mm"]]
    return [(p, (0, 1, 0)) for p in pts]


def countersink(p, n):
    """Clearance hole and 90 degree cone for an M2 countersunk screw, seat p on the outer face, n outwards."""
    n = V(*n)
    d = (M2_HEAD - M2_HOLE) / 2 + 0.3
    cone = cq.Solid.makeCone(M2_HOLE / 2, M2_HEAD / 2 + 0.3, d, V(*p) - n * (d - 0.3), n)
    return kit.cyl((V(*p) - n * 4).toTuple(), n.toTuple(), M2_HOLE, 6).fuse(cone)


# ---------------------------------------------------------------- the whip
def mast():
    d = (WING["mast_top_z_mm"] - wing_z(MAST[1])) / mast_axis().z
    return pitched(kit.prism(kit.hexagon(2.6, rot=30.0), mast_plane(-9.0), d + 9.0))


def mast_tip():
    d = (WING["mast_top_z_mm"] - wing_z(MAST[1])) / mast_axis().z
    ring = lambda r, h: (h, kit.hexagon(r, rot=30.0))  # noqa: E731
    pl = mast_plane(d - 4.0)
    t = kit.loft([ring(3.6, 0.0), ring(4.4, 4.0), ring(3.6, 7.0), ring(1.0, 10.0)][:2], pl).fuse(
        kit.loft([ring(4.4, 4.0), ring(4.4, 6.0), ring(1.2, 10.0)], pl))
    return pitched(t.cut(kit.prism(kit.hexagon(2.75, rot=30.0), mast_plane(d - 5.0), 5.1)).clean())
