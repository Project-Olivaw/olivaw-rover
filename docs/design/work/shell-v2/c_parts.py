"""Concept C, CANOPY: the structure. An open-air field rover: two low flanks (ribbed bulwarks) bolt to the
frame's spine bosses and the bulkhead; a tilted solar canopy and a sun visor float over the Jetson and the
lidar on black hexagonal struts; cargo panniers over the wheels are the battery doors. Numbers are mm in
the robot frame; the left side is drawn.
"""
import math

import cadquery as cq

import base
import kit

PT = kit.plane_through
SKIN = 1.2                                  # pannier skin (white PLA+)
FLANK_Y0, FLANK_T = 60.0, 1.6               # flank wall: inner face, thickness
FLANK_Z0, FLANK_Z1 = 124.0, 149.4           # flank bottom (on the spine bosses) and top
FLANK_X0, FLANK_X1 = base.BULK_BLOCK_X0 - 0.4, 70.0
RAIL_Y = 66.0                               # the outward rail's edge
STRUT_Y = 60.5
CANOPY_STRUTS = (-96.0, -20.0)
VISOR_STRUTS = (2.0, 58.0)
STRUT_R = 5.0                               # hexagonal struts, 10 mm across the corners
TILT, PIVOT_X, CANOPY_Z = 4.0, -57.0, 176.0  # canopy top: z 176 at x -57, rising 4 degrees towards the front
CANOPY_X = (-108.0, -6.0)
ROOF_Y = 67.0
PLATE = 1.6
VISOR_Z, VISOR_X = 181.0, (-4.0, 98.0)
LIDAR_HOLE = 31.5
COLLAR = 38.0                               # collar outer half width
BASKET = dict(y_in=78.0, z0=86.0, z1=118.0, y_out0=104.0, y_out1=112.0, x=98.0)
TAIL_X1 = base.BULK_BLOCK_X0 - 0.4
TAIL_X0 = TAIL_X1 - 2.4


# ---------------------------------------------------------------- flanks
def flank():
    """Left flank, white PETG: a 1.6 mm bulwark from the bulkhead to the camera, an outward rail on a 45
    degree corbel, corbelled pads with M3 inserts under the four struts, a foot on the spine boss (45, 35),
    an insert block at the rear end (M3 x 8 through the bulkhead). Prints standing on its bottom edge."""
    prof = [(FLANK_Y0, FLANK_Z0), (FLANK_Y0 + FLANK_T, FLANK_Z0), (FLANK_Y0 + FLANK_T, 142.0), (RAIL_Y, 146.4),
            (RAIL_Y, FLANK_Z1), (FLANK_Y0, FLANK_Z1)]
    f = kit.yz_prism(prof, FLANK_X0, FLANK_X1)
    pad = [(55.0, 145.0), (FLANK_Y0 + 0.1, 140.0), (FLANK_Y0 + 0.1, FLANK_Z1), (55.0, FLANK_Z1)]
    for x in CANOPY_STRUTS + VISOR_STRUTS:
        f = f.fuse(kit.yz_prism(pad, x - 5.0, x + 5.0))
    foot = kit.box(40.0, 50.0, 31.0, FLANK_Y0 + 0.1, FLANK_Z0, FLANK_Z0 + 2.4)
    end = kit.yz_prism([(56.0, 140.0), (FLANK_Y0 + 0.1, 140.0), (FLANK_Y0 + 0.1, FLANK_Z1), (56.0, FLANK_Z1)], FLANK_X0, FLANK_X0 + 6.0)
    f = kit.union(f, foot, end)
    for x in CANOPY_STRUTS + VISOR_STRUTS:
        f = f.cut(kit.cyl((x, STRUT_Y, FLANK_Z1 - 6.2), (0, 0, 1), 4.6, 7.0))
    f = f.cut(kit.cyl((45.0, 35.0, FLANK_Z0 - 1), (0, 0, 1), 3.4, 5.0))
    f = f.cut(kit.cyl((FLANK_X0 - 1, 58.0, 146.0), (1, 0, 0), 4.6, 7.2))
    f = f.cut(kit.cyl((-57.0, FLANK_Y0 - 0.5, 136.5), (0, 1, 0), base.PORT_D, FLANK_T + 0.1))   # speaker port: 0.4 mm knock-out
    return f.clean()


def rib_comb():
    """Orange greenhouse ribs glued on the flank's outer face: a 0.8 mm strip, eleven fins 2.4 wide."""
    y0 = FLANK_Y0 + FLANK_T
    strip = kit.box(-92.0, 56.0, y0, y0 + 0.8, 127.0, 140.0)
    fins = [kit.yz_prism([(y0, 126.0), (y0 + 3.6, 128.0), (y0 + 3.6, 139.0), (y0, 141.0)], x - 1.2, x + 1.2)
            for x in [-90.0 + 14.0 * k for k in range(11)]]
    return kit.union(strip, *fins)


# ---------------------------------------------------------------- canopy and visor
def tilt(s):
    """Local canopy frame (top of its plate at z = 0) to the robot: 4 degrees nose up round x = -57, z 176."""
    return s.rotate(cq.Vector(PIVOT_X, 0, 0), cq.Vector(PIVOT_X, 1, 0), -TILT).translate(cq.Vector(0, 0, CANOPY_Z))


def canopy():
    """White PLA+ canopy: a 1.6 mm plate with rounded corners (R 12), a 2.4 mm rim, hex lightening windows
    under the solar panel, four M3 seats over the struts. Printed plate down. Returns the local solid."""
    x0, x1 = CANOPY_X
    base_ = cq.Workplane("XY").center((x0 + x1) / 2, 0).rect(x1 - x0, 2 * ROOF_Y).extrude(PLATE).edges("|Z").fillet(12.0).val()
    base_ = base_.translate(cq.Vector(0, 0, -PLATE))
    rim = cq.Workplane("XY").center((x0 + x1) / 2, 0).rect(x1 - x0, 2 * ROOF_Y).extrude(2.4).edges("|Z").fillet(12.0).val()
    rim = rim.cut(cq.Workplane("XY").center((x0 + x1) / 2, 0).rect(x1 - x0 - 6.0, 2 * ROOF_Y - 6.0).extrude(3).edges("|Z").fillet(9.0).val()
                  .translate(cq.Vector(0, 0, -0.5)))
    c = base_.fuse(rim)
    win = kit.hex_field(kit.plane((0, 0, -PLATE), (0, 0, 1), (1, 0, 0)), (x0 + x1) / 2, 0.0, x1 - x0 - 26.0, 2 * ROOF_Y - 30.0,
                        16.0, 4.0, PLATE)
    c = c.cut(win)
    for x in CANOPY_STRUTS:
        for sy in (1, -1):
            c = c.cut(kit.cyl((x, sy * STRUT_Y, -5), (0, 0, 1), 3.4, 10))
    return c.clean()


def solar_panel():
    """Black PLA+ panel 1.2 mm on the canopy plate, inside the rim. Local frame."""
    x0, x1 = CANOPY_X
    p = cq.Workplane("XY").center((x0 + x1) / 2, 0).rect(x1 - x0 - 6.6, 2 * ROOF_Y - 6.6).extrude(1.2).edges("|Z").fillet(8.7).val()
    for x in CANOPY_STRUTS:
        for sy in (1, -1):
            p = p.cut(kit.cyl((x, sy * STRUT_Y, -1), (0, 0, 1), 7.0, 5))
    return p.clean()


def solar_grid():
    """Ice-blue grid, 0.8 mm, on the black panel: 1.2 mm lines round 13 mm cells, one connected piece."""
    x0, x1 = CANOPY_X
    xa, xb, ya = x0 + 6.0, x1 - 6.0, ROOF_Y - 6.5
    frame = kit.box(xa, xb, -ya, ya, 1.2, 2.0).cut(kit.box(xa + 1.6, xb - 1.6, -ya + 1.6, ya - 1.6, 1.0, 3.0))
    lines = [kit.box(x - 0.6, x + 0.6, -ya, ya, 1.2, 2.0) for x in [xa + 13.0 * k for k in range(1, int((xb - xa) / 13.0) + 1)] if x < xb - 3]
    lines += [kit.box(xa, xb, y - 0.6, y + 0.6, 1.2, 2.0) for y in [-ya + 13.0 * k for k in range(1, int(2 * ya / 13.0) + 1)] if y < ya - 3]
    g = kit.union(frame, *lines)
    for x in CANOPY_STRUTS:
        for sy in (1, -1):
            g = g.cut(kit.cyl((x, sy * STRUT_Y, -1), (0, 0, 1), 8.0, 5))
    return g.clean()


def canopy_under(x):
    """z of the canopy plate's underside at x (robot frame)."""
    return CANOPY_Z + (x - PIVOT_X) * math.tan(math.radians(TILT)) - PLATE / math.cos(math.radians(TILT))


def strut(x, top_z):
    """Black PETG hexagonal strut from the flank pad (z 149.4) to top_z: an M3 insert in each end; an M3 x 12
    set screw joins it to the insert in the pad, an M3 x 8 button screw holds the roof on its top."""
    s = kit.prism(kit.hexagon(STRUT_R, x, STRUT_Y, 0.0), kit.plane((0, 0, FLANK_Z1), (0, 0, 1), (1, 0, 0)), top_z - FLANK_Z1)
    s = s.cut(kit.cyl((x, STRUT_Y, FLANK_Z1 - 1), (0, 0, 1), 4.0, 7.5))
    return s.cut(kit.cyl((x, STRUT_Y, top_z - 6.5), (0, 0, 1), 4.0, 12.0)).clean()


def canopy_strut(x):
    s = strut(x, canopy_under(x) + 0.35)
    return s.intersect(tilt(kit.box(-400, 400, -400, 400, -400, -PLATE))).clean()


def visor_strut(x):
    return strut(x, VISOR_Z - PLATE)


def visor():
    """White PLA+ sun visor over the lidar and the camera: a 1.6 mm plate, the lidar through a square
    hole, widening into a brim bent 45 degrees down over the camera, plan corners cut. Printed top down."""
    x0, x1 = VISOR_X
    plan = [(x0, -ROOF_Y), (52.0, -ROOF_Y), (70.0, -82.0), (x1, -82.0), (x1, 82.0), (70.0, 82.0), (52.0, ROOF_Y), (x0, ROOF_Y)]
    p = kit.xy_prism(plan, VISOR_Z - PLATE, VISOR_Z)
    b = kit.xz_prism([(x1 - 1.0, VISOR_Z), (x1 + 6.0, VISOR_Z - 7.0), (x1 + 6.0 - 1.13, VISOR_Z - 8.13), (x1 - 1.0 - 0.66, VISOR_Z - PLATE)],
                     -82.0, 82.0)
    for sy in (1, -1):
        b = b.intersect(kit.hull([PT((1, sy, 0), (x1, sy * 74.0, 0))]))
    v = p.fuse(b)
    v = v.intersect(kit.hull([PT((1, 1, 0), (x1, 74.0, 0)), PT((1, -1, 0), (x1, -74.0, 0))]))
    lx, ly = base.LIDAR
    v = v.cut(kit.xy_prism(kit.chamfered_rect(LIDAR_HOLE, LIDAR_HOLE, 2.5, lx, ly), VISOR_Z - 5, VISOR_Z + 1))
    for x in VISOR_STRUTS:
        for sy in (1, -1):
            v = v.cut(kit.cyl((x, sy * STRUT_Y, VISOR_Z - 5), (0, 0, 1), 3.4, 10))
    return v.clean()


def collar():
    """Orange PLA+ collar on the visor round the lidar: an octagonal ring 3 mm, top chamfered 1 mm."""
    lx, ly = base.LIDAR
    o = kit.xy_prism(kit.chamfered_rect(COLLAR, COLLAR, 9.0, lx, ly), VISOR_Z, VISOR_Z + 3.0, ch=1.0)
    return o.cut(kit.xy_prism(kit.chamfered_rect(LIDAR_HOLE + 0.4, LIDAR_HOLE + 0.4, 2.9, lx, ly), VISOR_Z - 1, VISOR_Z + 5)).clean()


# ---------------------------------------------------------------- panniers (the battery doors)
def _out_n():
    b = BASKET
    dy, dz = b["y_out1"] - b["y_out0"], b["z1"] - b["z0"]
    L = math.hypot(dy, dz)
    return (0.0, dz / L, -dy / L)


def basket_planes():
    b = BASKET
    n = _out_n()
    return [PT((0, -1, 0), (0, b["y_in"], 0)), PT((0, 0, 1), (0, 0, b["z1"])), PT((0, 0, -1), (0, 0, b["z0"])),
            PT(n, (0, b["y_out0"], b["z0"])), PT((1, 0, 0), (b["x"], 0, 0)), PT((-1, 0, 0), (-b["x"], 0, 0)),
            PT((1, 1, 0), (b["x"], 100.0, 0)), PT((-1, 1, 0), (-b["x"], 100.0, 0)),
            PT((1, 0, -1), (b["x"], 0, 96.0)), PT((-1, 0, -1), (-b["x"], 0, 96.0))]


def wall_plane(x, z, off=0.0, inward=False):
    """A plane on the pannier's outer face at (x, z), `off` along the outward normal; local x = -x (reads
    left to right seen from the left), local y up the face."""
    b, n = BASKET, _out_n()
    y = b["y_out0"] + (z - b["z0"]) * (b["y_out1"] - b["y_out0"]) / (b["z1"] - b["z0"])
    o = (x, y + n[1] * off, z + n[2] * off)
    return kit.plane(o, n if not inward else tuple(-c for c in n), (-1, 0, 0))


def basket():
    """Left pannier: a skin open on top and inside, a hex-lattice front bay, a solid band for the name plate,
    a leaf-antenna socket, risers and tabs to the front deck post (M3 x 20) and behind the bulkhead
    (M3 x 10 through it into an insert)."""
    b = BASKET
    bp = basket_planes()
    s = kit.hull_shell(bp, SKIN, open_planes=(0, 1))
    inner = wall_plane(0.0, b["z0"], -SKIN)                       # local x = -x, local y up the face from z0
    cells = kit.hex_field(inner, -68.0, 16.0, 44.0, 25.0, 7.0, 1.6, SKIN + 0.2)    # the front bay, ahead of the plate
    s = s.cut(cells)
    global N_CELLS
    N_CELLS = len(cells.Solids())
    riser_f = kit.box(b["x"] - SKIN, b["x"], 76.2, 84.0, b["z0"], 122.4)
    tab_f = kit.box(86.0, b["x"], 31.0, 84.0, 120.0, 122.4).cut(kit.cyl((92.0, 34.0, 110), (0, 0, 1), 3.4, 20))
    riser_r = kit.box(-b["x"], -b["x"] + SKIN, 76.2, 84.0, b["z0"], 122.0)
    tab_r = kit.box(TAIL_X1 + 0.01, -b["x"] + SKIN, 76.2, 84.0, 108.0, 122.0).cut(kit.cyl((TAIL_X1 - 1, 80.0, 115.0), (1, 0, 0), 4.6, 6.2))
    ax, ay, az, _ = ANTENNA
    sock = kit.prism(kit.hexagon(5.0, ax, ay, 0.0), kit.plane((0, 0, b["z0"] + 0.6), (0, 0, 1), (1, 0, 0)), 12.0, ch_top=2.0)
    sock = sock.intersect(kit.hull(bp))
    sock = sock.cut(kit.prism(kit.hexagon(2.75, ax, ay, 0.0), kit.plane((0, 0, az), (0, 0, 1), (1, 0, 0)), 20))
    s = kit.union(s, riser_f, tab_f, riser_r, tab_r, sock)
    return s.clean()


ANTENNA = (-86.0, 99.0, BASKET["z0"] + 2.0, 160.0)          # x, y, bottom, top of the whip (the leaf above)
N_CELLS = 0
