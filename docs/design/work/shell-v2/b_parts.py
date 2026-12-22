"""Concept B, VECTOR: the body. A trapezoid hull (narrow roof, 55 degree side facets) over the Jetson and
the lidar tower with a raked tail, a black collar round the lidar, a black chevron visor over the camera
with slit-lamp cheeks, low wide wings over the wheels (the battery doors) carrying black skirts outside
the tyres with octagonal arches, the rear bulkhead. Numbers are mm in the robot frame; left side drawn.
"""
import math

import cadquery as cq

import base
import kit

PT = kit.plane_through
SKIN = 1.2
TOP_Z, BOT_Z = 176.0, 124.4
ROOF_Y, SIDE_Y, FACET_Z = 40.0, 74.0, 128.0     # roof half-width; the facet's foot (y, z)
TAIL_X1 = base.BULK_BLOCK_X0 - 0.4
TAIL_X0 = TAIL_X1 - 2.4
REAR_X, FRONT_X = TAIL_X0 - 1.25, 72.0
RAKE = ((REAR_X, 150.0), (-91.5, TOP_Z))        # the raked tail facet, (x, z) bottom and top
HOLE = 31.0                                     # square hole round the lidar (corners cut 2 mm)
COLLAR_OUT, COLLAR_TOP = 40.0, 183.0
VISOR_X0, VISOR_TOP, VISOR_BOT = 72.2, 180.0, 174.4
WING_IN, WING_IN_Z, WING_OUT, WING_OUT_Z, WING_BOT = 66.0, 122.0, 116.0, 106.0, 100.0
WING_X = 98.5
SKIRT_Y0, SKIRT_T = 116.0, 1.6
ARCH = 45.0                                     # apothem of the skirts' octagonal arches (tyre R 40 + 5)
BUZZER = (-50.0, 96.0)
SKIRT_SCREWS = (-90.0, -62.0, 62.0, 90.0)


def _sq(h, cx=0.0, cy=0.0, c=2.0):
    return kit.chamfered_rect(h, h, c, cx, cy)


def hull_planes():
    (rx, rz), (tx, tz) = RAKE
    s = [PT((0, 0, -1), (0, 0, BOT_Z)), PT((1, 0, 0), (FRONT_X, 0, 0)), PT((0, 0, 1), (0, 0, TOP_Z))]
    s += [PT((0, sy * (TOP_Z - FACET_Z), SIDE_Y - ROOF_Y), (0, sy * ROOF_Y, TOP_Z)) for sy in (1, -1)]
    s += [PT((0, sy, 0), (0, sy * SIDE_Y, 0)) for sy in (1, -1)]
    s += [PT((-1, 0, 0), (REAR_X, 0, 0)), PT((-(tz - rz), 0, tx - rx), (rx, 0, rz))]
    s += [PT((-1, sy, 0), (REAR_X, sy * 62.0, 0)) for sy in (1, -1)]
    s += [PT((1, sy, 0), (FRONT_X, sy * 62.0, 0)) for sy in (1, -1)]
    return s


def facet_plane(sy, x, z):
    """A plane on the outer face of a side facet at (x, z), normal into the hull, local x = robot x."""
    n = kit.V(0, sy * (TOP_Z - FACET_Z), SIDE_Y - ROOF_Y).normalized()
    y = sy * (ROOF_Y + (TOP_Z - z) * (SIDE_Y - ROOF_Y) / (TOP_Z - FACET_Z))
    return kit.plane((x, y, z), (-n.x, -n.y, -n.z), (1, 0, 0)), n


def hull():
    """(hull, roof cells, exhaust area): one piece, crown down on the bed; a roof hex grille over the
    Jetson, a hex panel in the left facet, a connector notch in the right one, radiator slots in the rake,
    feet down to the spine bosses, a rear wall that laps the bulkhead's two bosses."""
    hp = hull_planes()
    h = kit.hull_shell(hp, SKIN, open_planes=(0, 1))
    front = kit.box(FRONT_X - SKIN, FRONT_X, -SIDE_Y, SIDE_Y, BOT_Z, TOP_Z).cut(kit.box(FRONT_X - 5, FRONT_X + 1, -38.0, 38.0, BOT_Z - 1, TOP_Z - 6))
    h = h.fuse(front.intersect(kit.hull(hp)))
    h = h.cut(kit.xy_prism(_sq(HOLE, *base.LIDAR), TOP_Z - 14, TOP_Z + 2))
    roof = kit.plane((0, 0, TOP_Z - SKIN), (0, 0, 1), (1, 0, 0))
    cells = kit.hex_field(roof, -46.0, -4.0, 64.0, 60.0, 6.0, 1.6, SKIN + 2)
    h = h.cut(cells)
    pl, _ = facet_plane(1, 0.0, 148.0)
    panel = kit.hex_field(pl, -46.0, 0.0, 70.0, 24.0, 5.6, 1.5, 4.0)
    h = h.cut(panel)
    notch = [(-84.0, 118.0), (-18.0, 118.0), (-14.0, 122.0), (-14.0, 146.0), (-18.0, 150.0), (-84.0, 150.0)]
    h = h.cut(kit.prism(notch, kit.plane((0, -40.0, 0), (0, -1, 0), (1, 0, 0)), 40))
    (rx, rz), (tx, tz) = RAKE
    L = math.hypot(tx - rx, tz - rz)
    n = (-(tz - rz) / L, 0.0, (tx - rx) / L)
    mid = ((rx + tx) / 2, (rz + tz) / 2)
    rake = kit.plane((mid[0] + n[0] * 0.01, 0, mid[1] + n[2] * 0.01), (-n[0], 0, -n[2]), (0, 1, 0))
    slots = kit.slot_field(rake, 0.0, 0.0, 9, 9.0, 18.0, 3.2, 4.0, along_x=False)
    h = h.cut(slots)
    h = kit.union(h, *feet())
    n_cells = len(cells.Solids())
    hexa = math.sqrt(3) / 2
    areas = dict(intake=n_cells * hexa * 36.0,
                 exhaust=len(panel.Solids()) * hexa * 5.6 ** 2 + 66.0 * (150.0 - BOT_Z) + 9 * ((18.0 - 3.2) * 3.2 + math.pi * 1.6 ** 2))
    return h.clean(), areas


def feet():
    """45 degree slabs from the side facets down to the frame's spine bosses (45, +-35), 7 mm pads."""
    out = []
    inner = kit.hull(kit.hull_grow(hull_planes(), -0.3))
    for sy in (1, -1):
        prof = [(30.0, 124.2), (38.0, 124.2), (72.0, 158.2), (72.0, 161.6), (38.0, 127.6), (30.0, 127.6)]
        f = kit.yz_prism([(sy * y, z) for y, z in prof], 41.5, 48.5).intersect(kit.hull(hull_planes()))
        f = f.cut(kit.cyl((45.0, sy * 35.0, 120.0), (0, 0, 1), 3.4, 12))
        out.append(f if inner else f)
    return out


def collar():
    """Black PETG collar round the lidar, 7 mm tall, stopped at the visor; four M2 counterbored to the roof."""
    lx, ly = base.LIDAR
    c = kit.xy_prism(kit.chamfered_rect(COLLAR_OUT, COLLAR_OUT, 13.0, lx, ly), TOP_Z + 0.01, COLLAR_TOP)
    c = cq.Workplane().add(c).edges(">Z").chamfer(2.5).val()
    c = c.cut(kit.xy_prism(_sq(HOLE, lx, ly), TOP_Z - 1, COLLAR_TOP + 1)).cut(kit.box(FRONT_X, 140, -60, 60, 150, 190))
    for x, y in collar_screws():
        c = c.cut(kit.cyl((x, y, TOP_Z - 1), (0, 0, 1), 2.4, 10)).cut(kit.cyl((x, y, COLLAR_TOP - 1.4), (0, 0, 1), 4.4, 2))
    for i, a in enumerate((135.0, 180.0, 225.0)):                # three tick grooves on the top
        r = (HOLE + COLLAR_OUT) / 2
        g = kit.box(-3.5, 3.5, -0.7, 0.7, COLLAR_TOP - 0.7, COLLAR_TOP + 1).rotate(kit.V(0, 0, 0), kit.V(0, 0, 1), a)
        c = c.cut(g.translate(kit.V(lx + r * math.cos(math.radians(a)), ly + r * math.sin(math.radians(a)), 0)))
    return c.clean()


def collar_screws():
    lx, ly = base.LIDAR
    r = (HOLE + COLLAR_OUT) / 2
    return [(lx - r, ly + 16.0), (lx - r, ly - 16.0), (lx + 14.0, ly + r), (lx + 14.0, ly - r)]


def visor_planes():
    return [PT((0, 0, -1), (0, 0, VISOR_BOT)), PT((0, 0, 1), (0, 0, VISOR_TOP)), PT((-1, 0, 0), (VISOR_X0, 0, 0)),
            PT((0, 1, 0), (0, 94.0, 0)), PT((0, -1, 0), (0, -94.0, 0)),
            PT((1, 0.16, 0), (121.0, 0, 0)), PT((1, -0.16, 0), (121.0, 0, 0)),
            PT((1, 0.16, 0.9), (121.0, 0, 175.6)), PT((1, -0.16, 0.9), (121.0, 0, 175.6))]


def visor():
    """Black chevron visor over the camera: hollow, open below, a sloped chevron front; two cheeks beside
    the camera's ends with two slit lamps each and a 45 degree chin. Printed top down."""
    v = kit.hull_shell(visor_planes(), SKIN, open_planes=(0,))
    for sy in (1, -1):
        v = v.fuse(cheek(sy))
    for sy in (1, -1):
        for z in (163.0, 157.0):
            v = v.cut(lamp_slit(sy, z, 0.25))
    return v.clean()


def cheek_planes(sy):
    y0, y1 = (84.6, 94.0) if sy > 0 else (-94.0, -84.6)
    return [PT((0, 0, 1), (0, 0, VISOR_BOT + 0.6)), PT((0, 0, -1), (0, 0, 141.0)), PT((-1, 0, 0), (90.0, 0, 0)),
            PT((0, 1, 0), (0, y1, 0)), PT((0, -1, 0), (0, y0, 0)), PT((1, 0, 0), (121.0 - 0.16 * 94.0, 0, 0)),
            PT((1, 0, -1), (106.0, 0, 147.0))]


def cheek(sy):
    return kit.hull_shell(cheek_planes(sy), SKIN, open_planes=(0, 1))


def lamp_slit(sy, z, grow=0.0):
    x = 121.0 - 0.16 * 94.0
    return kit.box(x - 3, x + 1, sy * 89.3 - 3.4 - grow, sy * 89.3 + 3.4 + grow, z - 1.1 - grow, z + 1.1 + grow)


def lamp(sy, z):
    x = 121.0 - 0.16 * 94.0
    return kit.box(x - SKIN, x - 0.2, sy * 89.3 - 3.3, sy * 89.3 + 3.3, z - 1.0, z + 1.0)


def wing_planes():
    return [PT((0, -1, 0), (0, WING_IN, 0)), PT((0, 0, -1), (0, 0, WING_BOT)),
            PT((0, WING_IN_Z - WING_OUT_Z, WING_OUT - WING_IN), (0, WING_IN, WING_IN_Z)), PT((0, 1, 0), (0, WING_OUT, 0)),
            PT((1, 0, 0.55), (WING_X, 0, WING_BOT)), PT((-1, 0, 0), (-WING_X, 0, 0)),
            PT((1, 1, 0), (WING_X, 104.0, 0)), PT((-1, 1, 0), (-WING_X, 104.0, 0))]


def wing_normal():
    return kit.V(0, WING_IN_Z - WING_OUT_Z, WING_OUT - WING_IN).normalized()


def wing_z(y):
    return WING_IN_Z - (y - WING_IN) * (WING_IN_Z - WING_OUT_Z) / (WING_OUT - WING_IN)


def wing():
    """The left wing, a battery door: a low facet over the wheels, open inside and below; screw bosses
    for the skirt, a tab to the front deck post (M3 x 20), a tab behind the bulkhead (M3 x 10 into an
    insert), an antenna socket at the front corner, the speaker's knock-out port at the back."""
    wp = wing_planes()
    w = kit.hull_shell(wp, SKIN, open_planes=(0, 1))
    for x in SKIRT_SCREWS:
        b = kit.box(x - 3.5, x + 3.5, WING_OUT - 6.0, WING_OUT - 0.5, WING_BOT, WING_OUT_Z - 0.5)
        w = w.fuse(b.cut(kit.cyl((x, WING_OUT + 1, 104.0), (0, -1, 0), 1.6, 8)))
    tab = kit.box(84.0, 96.0, 31.0, WING_IN + SKIN, 120.0, 122.6).cut(kit.cyl((92.0, 34.0, 110), (0, 0, 1), 3.4, 20))
    rear = kit.box(TAIL_X1 + 0.01, -WING_X + 2.5, 64.0, 72.0, 110.0, 121.5).cut(kit.cyl((TAIL_X1 - 1, 68.0, 117.0), (1, 0, 0), 4.6, 6.2))
    w = kit.union(w, tab, rear, socket())
    w = w.cut(kit.prism(kit.hexagon(2.75, *MAST_AT, 0.0), kit.plane((0, 0, wing_z(MAST_AT[1]) - 4.2), (0, 0, 1), (1, 0, 0)), 20))
    n = wing_normal()
    port = kit.V(SPK_AT[0], SPK_AT[1], wing_z(SPK_AT[1])) - n * (SKIN + 0.2)
    w = w.cut(kit.cyl(port.toTuple(), n.toTuple(), base.PORT_D, SKIN - 0.4 + 0.2))
    return w.clean()


MAST_AT = (80.0, 104.0)
SPK_AT = (-80.5, 86.0)


def socket():
    x, y = MAST_AT
    z = wing_z(y)
    return kit.prism(kit.hexagon(5.0, x, y, 0.0), kit.plane((0, 0, z - 11.0), (0, 0, 1), (1, 0, 0)), 11.0).intersect(kit.hull(wing_planes()))


def skirt():
    """Black PETG skirt outside the tyres (8 mm off them), octagonal arches showing the hub caps, four
    M2 x 6 into the wing's bosses. Prints flat."""
    pts = [(-100.0, 60.0), (-94.0, 54.0), (94.0, 54.0), (100.0, 60.0), (100.0, 104.0), (96.0, 108.0), (-96.0, 108.0), (-100.0, 104.0)]
    s = kit.xz_prism(pts, SKIRT_Y0, SKIRT_Y0 + SKIRT_T, ch=0.8)
    for ax in (72.0, -72.0):
        s = s.cut(kit.xz_prism(kit.chamfered_rect(ARCH, ARCH, ARCH * (2 - math.sqrt(2)), ax, 40.0), SKIRT_Y0 - 1, SKIRT_Y0 + 5))
    for x in SKIRT_SCREWS:
        s = s.cut(kit.cyl((x, SKIRT_Y0 - 1, 104.0), (0, 1, 0), 2.4, 5))
    out = kit.plane((0, SKIRT_Y0 + SKIRT_T, 0), (0, -1, 0), (1, 0, 0))
    s = s.cut(kit.slot_field(out, 0.0, 70.0, 5, 6.0, 16.0, 2.6, SKIRT_T, along_x=False))
    return s.clean()


def tail():
    """The rear bulkhead: 2.4 mm, two M3 into the frame's rear blocks, the two switches, radiator slots over
    the rear driver, two red light-strip slots, the buzzer ring with a knock-out grille, two insert bosses
    the hull's rear wall screws into, the wings' rear screws."""
    t, x0, x1 = 2.4, TAIL_X0, TAIL_X1
    pts = [(-62.0, 58.0), (62.0, 58.0), (74.0, 70.0), (74.0, 116.0), (66.0, BOT_Z - 0.2), (40.0, BOT_Z - 0.2),
           (40.0, 135.0), (-40.0, 135.0), (-40.0, BOT_Z - 0.2), (-66.0, BOT_Z - 0.2), (-74.0, 116.0), (-74.0, 70.0)]
    plate = kit.yz_prism(pts, x0, x1)
    inner = kit.plane((x1, 0, 0), (-1, 0, 0), (0, -1, 0))
    holes = [kit.cyl((x0 - 1, sy * 57.0, 73.0), (1, 0, 0), 22.0, t + 2) for sy in (1, -1)]
    holes += [kit.cyl((x0 - 1, sy * c[0], c[1]), (1, 0, 0), 3.4, t + 2) for sy in (1, -1) for c in ((16.0, 114.0), (68.0, 117.0))]
    holes += [kit.slot_field(inner, 0.0, 86.0, 7, 5.6, 28.0, 2.8, t, along_x=False)]
    holes += [light_slot(sy, 0.2) for sy in (1, -1)]
    for h in holes:
        plate = plate.cut(h)
    for sy in (1, -1):
        boss = kit.cyl((x1 - 0.01, sy * 30.0, 130.0), (1, 0, 0), 9.4, 6.0).cut(kit.cyl((x1 - 1, sy * 30.0, 130.0), (1, 0, 0), 4.6, 8))
        plate = plate.fuse(boss)
    by, bz = BUZZER
    ring = kit.cyl((x1 - 0.01, by, bz), (1, 0, 0), 14.8, 4.0).cut(kit.cyl((x1 - 1, by, bz), (1, 0, 0), 12.4, 6))
    plate = plate.fuse(ring)
    for k in range(7):
        r, a = (0.0 if k == 0 else 4.4), math.radians(60 * k + 30)
        plate = plate.cut(kit.cyl((x1 + 0.5, by + r * math.cos(a), bz + r * math.sin(a)), (-1, 0, 0), 2.0, t + 0.1))
    return plate.clean()


def light_slot(sy, grow=0.0):
    return kit.box(TAIL_X0 - 1, TAIL_X1 + 1, min(sy * 26.0, sy * 60.0) - grow, max(sy * 26.0, sy * 60.0) + grow, 106.0 - grow, 109.6 + grow)


def tail_light(sy):
    return kit.box(TAIL_X0 - 0.6, TAIL_X1, min(sy * 26.0, sy * 60.0), max(sy * 26.0, sy * 60.0), 106.0, 109.6)


def tail_hazard():
    pl = kit.plane((TAIL_X0, 0.0, 63.5), (-1, 0, 0), (0, -1, 0))
    return base.hazard(pl, 76.0, 9.0, t=0.8, stripe=2.6)
