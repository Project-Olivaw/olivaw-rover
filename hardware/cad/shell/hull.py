"""The hull: a wedge over the Jetson and the lidar tower, highest at the front edge, its sides closing in towards
the front, a raked radiator at the back. One piece, 1.2 mm, printed crown down. And the collar round the
lidar, black, behind the visor's arms."""
import math

import cadquery as cq
from layout import BULK_BLOCK_X0, LIDAR_X, SHELL_BOSS_H, SPINE_BOSSES, UP_Z1

from shell import kit
from shell.dims import BOSS_D, GAP, HULL, INSERT_D, INSERT_L, M3_HEAD, M3_HOLE, PLATE_T, SKIN, TAIL, VISOR, WING

PT = kit.plane_through
FX, TOP, SLOPE = HULL["front_x_mm"], HULL["roof_z_mm"], HULL["roof_slope"]
BOT = HULL["bottom_z_mm"]
TAIL_X1 = BULK_BLOCK_X0 - GAP                 # the bulkhead's inner and outer faces
TAIL_X0 = TAIL_X1 - PLATE_T
REAR_X = TAIL_X0 - SKIN                       # the hull's rear wall laps the bulkhead
BOT_SLOPE = math.tan(math.radians(WING["pitch_deg"]))
ROOF_N = (-SLOPE, 0.0, 1.0)
HOLE = HULL["lidar_hole_half_mm"]
FACET = (HULL["roof_half_mm"], HULL["side_half_mm"], HULL["facet_foot_z_mm"])
TX = HULL["taper_x_mm"]
FOOT_Z = UP_Z1 + SHELL_BOSS_H                 # top of the frame's two spine bosses
ACCESS_D = 7.0                                # driver holes over the feet, hidden by the arms and the collar
COLLAR_SCREWS = [(LIDAR_X - 35.5, 23.0), (LIDAR_X - 35.5, -23.0)]
NOTCH = [(-86.0, 118.0), (-14.0, 118.0), (-14.0, 142.0), (-22.0, 150.0), (-80.0, 150.0), (-86.0, 144.0)]
CELL, WEB = 6.0, 1.6
RAKE_SLOTS = dict(n=9, pitch=9.0, length=15.0, width=3.2)


def bottom_z(x):
    return BOT - (x - REAR_X) * BOT_SLOPE


def roof_z(x):
    return TOP + (x - FX) * SLOPE


def facet_normal(sy):
    (ry, sidey, fz), k = FACET, HULL["taper"]
    dz, dy = roof_z(TX) - fz, sidey - ry
    return cq.Vector(k * dz, sy * dz, dy).normalized()


def planes():
    ry, sidey, _ = FACET
    k, lean = HULL["taper"], HULL["front_lean"]
    rz, tx = HULL["rake_foot_z_mm"], HULL["rake_top_x_mm"]
    s = [PT((-BOT_SLOPE, 0, -1), (REAR_X, 0, BOT)), PT((1, 0, -lean), (FX, 0, TOP)), PT(ROOF_N, (FX, 0, TOP))]
    s += [PT(facet_normal(sy).toTuple(), (TX, sy * ry, roof_z(TX))) for sy in (1, -1)]
    s += [PT((k, sy, 0), (TX, sy * sidey, 0)) for sy in (1, -1)]
    s += [PT((-1, 0, 0), (REAR_X, 0, 0)), PT((-(roof_z(tx) - rz), 0, tx - REAR_X), (REAR_X, 0, rz))]
    s += [PT((-1, sy, 0), (REAR_X, sy * 62.0, 0)) for sy in (1, -1)]
    s += [PT((1, sy, 0), (FX, sy * 58.0, 0)) for sy in (1, -1)]
    return s


def on_facet(sy, x, z):
    """(point of the side facet's outer face at (x, z), its outward normal)."""
    n = facet_normal(sy)
    p0 = cq.Vector(TX, sy * FACET[0], roof_z(TX))
    return cq.Vector(x, (n.dot(p0) - n.x * x - n.z * z) / n.y, z), n


def boss(x, y, z_top):
    """An insert boss under the roof at (x, y), its hole from the top."""
    h = INSERT_L + 0.2
    return kit.cyl((x, y, z_top - SKIN - h), (0, 0, 1), BOSS_D, h + SKIN), kit.cyl((x, y, z_top - INSERT_L), (0, 0, 1), INSERT_D, INSERT_L + 5)


def bosses():
    arms = [(x, sy * y) for x, y in VISOR["arm_screws_mm"] for sy in (1, -1)]
    return [boss(x, y, roof_z(x)) for x, y in arms + COLLAR_SCREWS]


def feet():
    """45 degree struts from the side facets down onto the frame's two bosses."""
    out, body = [], kit.hull(planes())
    for x, y in SPINE_BOSSES:
        sy = 1 if y > 0 else -1
        prof = [(30.2, FOOT_Z), (39.8, FOOT_Z), (80.0, FOOT_Z + 40.2), (80.0, FOOT_Z + 45.0), (38.4, FOOT_Z + 3.4), (30.2, FOOT_Z + 3.4)]
        f = kit.yz_prism([(sy * a, b) for a, b in prof], x - 4.7, x + 4.7)
        ribs = [kit.yz_prism([(sy * a, b) for a, b in ((30.2, FOOT_Z), (30.2, FOOT_Z + 3.4), (80.0, FOOT_Z + 53.2), (80.0, FOOT_Z + 42.0), (38.0, FOOT_Z))],
                             x + a, x + a + 1.0) for a in (3.7, -4.7)]               # they carry the seat when it prints
        f = f.fuse(*ribs)
        below = kit.box(-200, 200, -50, 50, 0, BOT)
        out.append(f.cut(kit.cyl((x, y, FOOT_Z - 1), (0, 0, 1), M3_HOLE, 12)).intersect(body.fuse(below)))
    return out


def rake_plane():
    rz, tx = HULL["rake_foot_z_mm"], HULL["rake_top_x_mm"]
    dx, dz = tx - REAR_X, roof_z(tx) - rz
    n = cq.Vector(-dz, 0, dx).normalized()
    mid = cq.Vector(REAR_X + dx / 2, 0, rz + dz / 2)
    return kit.plane((mid + n * 0.01).toTuple(), (-n).toTuple(), (0, 1, 0))


def hull():
    """(hull, {intake, exhaust} open area in mm2)."""
    hp = planes()
    body = kit.hull(hp)
    h = kit.hull_shell(hp, SKIN, open_planes=(0,))
    h = h.cut(kit.xz_prism([(40.0, BOT - 20), (90.0, BOT - 20), (90.0, TOP - 7.0), (40.0, TOP - 7.0)], -39.0, 39.0)
              .cut(kit.box(0, FX - 14.0, -60, 60, 0, 300)))                       # the front stays open for the tower
    lugs = bosses()
    h = kit.union(h, *[b.intersect(body) for b, _ in lugs])
    h = h.cut(kit.xy_prism(kit.chamfered_rect(HOLE, HOLE, 2.0, LIDAR_X, 0.0), TOP - 25, TOP + 5))
    for _, hole in lugs:
        h = h.cut(hole)
    for x, y in SPINE_BOSSES:
        h = h.cut(kit.cyl((x, y, TOP - 20), (0, 0, 1), ACCESS_D, 30))
        h = h.cut(kit.box(x - ACCESS_D / 2, x + ACCESS_D / 2, min(y, 0.85 * y), max(y, 0.85 * y), TOP - 20, TOP + 10))
    roof = kit.plane((-46.0, 0, roof_z(-46.0)), ROOF_N, (1, 0, SLOPE))
    cells = kit.hex_field(roof, 0.0, -4.0, 66.0, 62.0, CELL, WEB, SKIN).translate(cq.Vector(0, 0, -SKIN / 2))
    h = h.cut(cells)
    p, n = on_facet(1, -46.0, 148.0)
    panel = kit.hex_field(kit.plane(p.toTuple(), (-n).toTuple(), (1, -HULL["taper"], 0)), 0.0, 0.0, 70.0, 24.0, 5.6, 1.5, SKIN + 1)
    h = h.cut(panel)
    h = h.cut(kit.prism(NOTCH, kit.plane((0, -40.0, 0), (0, -1, 0), (1, 0, 0)), 45))
    r = RAKE_SLOTS
    h = h.cut(kit.slot_field(rake_plane(), 0.0, 0.0, r["n"], r["pitch"], r["length"], r["width"], 3.0, along_x=False))
    h = kit.union(h, *feet())
    for sy in (1, -1):
        y, z = TAIL["hull_screw_mm"]
        h = h.cut(kit.cyl((REAR_X - 1, sy * y, z), (1, 0, 0), M3_HOLE, 4.0))
    hexa = math.sqrt(3) / 2
    slot = (r["length"] - r["width"]) * r["width"] + math.pi * r["width"] ** 2 / 4
    areas = dict(intake=len(cells.Solids()) * hexa * CELL ** 2,
                 exhaust=len(panel.Solids()) * hexa * 5.6 ** 2 + 66.0 * (150.0 - BOT) + r["n"] * slot)
    return h.clean(), areas


def collar():
    """A U round the back of the lidar, parallel to the roof, two M3 down into the roof's bosses; the visor's arms
    close it at the front. Bottom down on the bed."""
    t, half = HULL["collar_mm"], HULL["collar_half_mm"]
    pl = kit.plane((LIDAR_X, 0, roof_z(LIDAR_X)), ROOF_N, (1, 0, SLOPE))
    c = kit.prism(kit.chamfered_rect(half, half, 13.0), pl, t, ch_top=1.8)
    c = c.cut(kit.xy_prism(kit.chamfered_rect(HOLE + 0.4, HOLE + 0.4, 2.0, LIDAR_X, 0.0), TOP - 30, TOP + 20))
    c = c.cut(kit.box(VISOR["arm_x0_mm"] - GAP, 200, -80, 80, 100, 250))
    for x, y in COLLAR_SCREWS:
        c = c.cut(kit.cyl((x, y, 150), (0, 0, 1), M3_HOLE, 50)).cut(kit.cyl((x, y, collar_seat(x)), (0, 0, 1), M3_HEAD + 0.7, 20))
    for a in (150.0, 180.0, 210.0):                                       # three tick grooves on the top
        g = kit.box(-2.5, 2.5, -0.7, 0.7, t - 0.8, t + 1).rotate(kit.V(0, 0, 0), kit.V(0, 0, 1), a)
        r = (HOLE + half) / 2 / math.cos(math.radians(a - 180.0))
        g = g.translate(kit.V(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0))
        c = c.cut(g.transformShape(pl.rG))
    return c.clean()


def collar_seat(x):
    return roof_z(x) + 2.4
