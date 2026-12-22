"""Concept A, EXPEDITION: the geometry. A faceted hexagonal-section carapace in two halves over the
Jetson and the lidar tower, a hollow octagonal sensor head round the lidar with a brow over the camera
and two lamp ears, sponson pods over the wheels (the battery doors) with fender lips, a TPU bumper, a
chin with the OLED eye, a rear bulkhead. Numbers are mm in the robot frame; the left side is drawn.
"""
import math

import cadquery as cq

import base
import kit

PT = kit.plane_through
SKIN = 1.2                      # carapace, head and pod skins (white PLA+): the facets stiffen them
SPLIT_X = -8.0                  # the carapace's two halves meet here (a 6 mm lap, two M3)
TOP_Z, SHO_Z, BOT_Z = 170.0, 152.0, 124.4
SIDE_Y, TOP_Y = 66.0, 48.0
TAIL_X1 = base.BULK_BLOCK_X0 - 0.4     # the bulkhead's inner face, 0.4 mm behind the frame's rear blocks
TAIL_X0 = TAIL_X1 - 2.4
REAR_X, FRONT_X = TAIL_X0 - 1.25, 71.0
LIDAR_HOLE = 31.0               # half-width of the square hole round the lidar (body +-27.8, corners cut 2 mm)
HEAD_OUT, HEAD_TOP = 48.0, 182.6
HEAD_FRONT_Z = 174.4            # the head's front half stays over the camera (171.7 at its highest)
POD_TOP, POD_IN, POD_OUT, POD_BOT = 123.6, 62.0, 112.0, 86.0
POD_X = 98.0
FENDER_R = 46.0                 # fender lips: 6 mm over the tyre
BUZZER = (-50.0, 100.0)         # (y, z) of the buzzer ring on the bulkhead's inner face


def carapace_planes():
    s = [PT((0, 0, -1), (0, 0, BOT_Z)), PT((1, 0, 0), (FRONT_X, 0, 0)), PT((0, 0, 1), (0, 0, TOP_Z))]
    s += [PT((0, sy, 0), (0, sy * SIDE_Y, 0)) for sy in (1, -1)]
    s += [PT((0, sy, 1), (0, sy * SIDE_Y, SHO_Z)) for sy in (1, -1)]
    s += [PT((-1, 0, 0), (REAR_X, 0, 0)), PT((-1, 0, 1), (REAR_X, 0, 158.0))]
    s += [PT((-1, sy, 0), (REAR_X, sy * 62.0, 0)) for sy in (1, -1)]
    s += [PT((1, sy, 0), (FRONT_X, sy * 58.0, 0)) for sy in (1, -1)]
    return s


def _octagon(h, cx=0.0, cy=0.0):
    return kit.chamfered_rect(h, h, h * (2 - math.sqrt(2)), cx, cy)


def _hole(h, cx=0.0, cy=0.0):
    return kit.chamfered_rect(h, h, 2.0, cx, cy)


def carapace():
    """(rear half, fore half, crown vent cells, window area): hollow, open below and in front of the
    tower; a crown hex grille over the Jetson fan, a connector window on the right, gills on the left."""
    cp = carapace_planes()
    body = kit.hull_shell(cp, SKIN, open_planes=(0, 1))
    front = kit.box(FRONT_X - SKIN, FRONT_X, -SIDE_Y, SIDE_Y, BOT_Z, TOP_Z)
    front = front.cut(kit.box(FRONT_X - 5, FRONT_X + 1, -38.0, 38.0, BOT_Z - 1, TOP_Z - 6))
    body = body.fuse(front.intersect(kit.hull(cp))).clean()
    lx, ly = base.LIDAR
    body = body.cut(kit.xy_prism(_hole(LIDAR_HOLE, lx, ly), TOP_Z - 12, TOP_Z + 2))
    crown = kit.plane((0, 0, TOP_Z - SKIN), (0, 0, 1), (1, 0, 0))
    cells = kit.hex_field(crown, -46.0, -4.0, 64.0, 60.0, 6.0, 1.6, SKIN + 2)
    body = body.cut(cells)
    window = [(-84.0, 118.0), (-18.0, 118.0), (-14.0, 122.0), (-14.0, 146.0), (-18.0, 149.0), (-84.0, 149.0)]
    body = body.cut(kit.prism(window, kit.plane((0, -SIDE_Y + 3, 0), (0, -1, 0), (1, 0, 0)), 6))
    left = kit.plane((0, SIDE_Y + 1, 0), (0, -1, 0), (1, 0, 0))
    gills = kit.slot_field(left, -40.0, 140.0, 6, 9.0, 22.0, 3.6, 6, along_x=False)
    body = body.cut(gills)
    for x in (-70.0, 20.0):                                                   # panel lines across the crown
        body = body.cut(kit.box(x - 0.6, x + 0.6, -TOP_Y + 4, TOP_Y - 4, TOP_Z - 0.6, TOP_Z + 1))
    win_area = 66.0 * (149.0 - BOT_Z)
    gill_area = 6 * (22.0 - 3.6) * 3.6 + 6 * math.pi * 1.8 ** 2
    n_cells = len(cells.Solids())
    rear = body.intersect(kit.box(-200, SPLIT_X, -100, 100, 0, 200)).clean()
    fore = body.intersect(kit.box(SPLIT_X, 200, -100, 100, 0, 200)).clean()
    for sy in (1, -1):                                  # splice tabs inside the fore half's side walls (M2 x 6)
        yi = SIDE_Y - SKIN
        a = kit.box(SPLIT_X - 4.0, SPLIT_X, min(sy * (yi - 1.6), sy * (yi + 0.3)), max(sy * (yi - 1.6), sy * (yi + 0.3)), 130.0, 148.0)
        b = kit.box(SPLIT_X - 0.1, SPLIT_X + 7.0, min(sy * (yi - 1.6), sy * yi), max(sy * (yi - 1.6), sy * yi), 130.0, 148.0)
        rear = rear.fuse(a).fuse(b.cut(kit.cyl((SPLIT_X + 3.5, sy * 70.0, 139.0), (0, -sy, 0), 1.6, 10)))
    rear = rear.clean()
    return rear, fore, n_cells * math.sqrt(3) / 2 * 36.0, win_area, gill_area


def feet():
    """Two feet from the fore half's side walls down to the frame's spine bosses (45, +-35): a 45 degree
    slab and a 7 mm pad (an M3 x 8 into the boss's insert). They print without support, crown down."""
    out = []
    for sy in (1, -1):
        prof = [(30.0, 124.2), (38.0, 124.2), (SIDE_Y - 0.4, 124.2 + SIDE_Y - 0.4 - 38.0),
                (SIDE_Y - 0.4, 127.6 + SIDE_Y - 0.4 - 38.0), (38.0, 127.6), (30.0, 127.6)]
        f = kit.yz_prism([(sy * y, z) for y, z in prof], 41.5, 48.5)
        out.append(f.cut(kit.cyl((45.0, sy * 35.0, 120.0), (0, 0, 1), 3.4, 12)))
    return out


def sensor_head():
    """The hollow octagonal head round the lidar, open below, its front half over the camera; four M2
    bosses down to the crown, heads in counterbores. Printed top down."""
    lx, ly = base.LIDAR
    ring = kit.xy_prism(_octagon(HEAD_OUT, lx, ly), TOP_Z + 0.3, HEAD_TOP)
    ring = cq.Workplane().add(ring).edges(">Z").chamfer(4.0).val()
    cav = kit.xy_prism(_octagon(HEAD_OUT - SKIN, lx, ly), TOP_Z - 1, HEAD_TOP - SKIN)
    ring = ring.cut(cq.Workplane().add(cav).edges(">Z").chamfer(3.4).val())
    ring = ring.fuse(kit.xy_prism(_hole(LIDAR_HOLE + SKIN, lx, ly), TOP_Z + 0.3, HEAD_TOP))
    ring = ring.cut(kit.box(70.0, 130.0, -100, 100, 150, HEAD_FRONT_Z))
    head = ring
    head = head.cut(kit.xy_prism(_hole(LIDAR_HOLE, lx, ly), TOP_Z - 1, HEAD_TOP + 1))
    for x, y in head_screws():
        head = head.fuse(kit.cyl((x, y, TOP_Z + 0.3), (0, 0, 1), 6.4, HEAD_TOP - TOP_Z - 0.3))
        head = head.cut(kit.cyl((x, y, TOP_Z), (0, 0, 1), 2.4, 20)).cut(kit.cyl((x, y, HEAD_TOP - 1.4), (0, 0, 1), 4.4, 2))
    for i in range(5):                                                       # tick grooves on the ring's top
        a = math.radians(90 + 45 * i)
        c = (lx + (HEAD_OUT - 7.0) * math.cos(a), ly + (HEAD_OUT - 7.0) * math.sin(a))
        g = kit.box(-3.0, 3.0, -0.6, 0.6, HEAD_TOP - 0.6, HEAD_TOP + 1).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), math.degrees(a))
        head = head.cut(g.translate(cq.Vector(*c, 0)))
    return head.clean()


def head_screws():
    lx, ly = base.LIDAR
    r = (LIDAR_HOLE + HEAD_OUT) / 2
    return [(lx - r, ly + 14.0), (lx - r, ly - 14.0), (lx + 6.0, ly + r), (lx + 6.0, ly - r)]


BROW_TOP, BROW_NOSE, BROW_WING = 179.6, 121.0, 110.0   # the brow's top, its chevron's tip and wing ends (x)
EAR_Y = (84.6, 94.0)


def brow_planes():
    k = (BROW_NOSE - BROW_WING) / EAR_Y[1]
    s = [PT((0, 0, -1), (0, 0, HEAD_FRONT_Z)), PT((0, 0, 1), (0, 0, BROW_TOP)), PT((-1, 0, 0), (62.0, 0, 0))]
    s += [PT((0, sy, 0), (0, sy * EAR_Y[1], 0)) for sy in (1, -1)]
    s += [PT((1, sy * k, 0), (BROW_NOSE, 0, 0)) for sy in (1, -1)]
    s += [PT((1, sy * k, 1.0), (BROW_NOSE, 0, HEAD_FRONT_Z + 1.6)) for sy in (1, -1)]
    return s


def brow():
    """The black brow over the camera: a hollow chevron visor, open below, hugging the head's front
    facets; a lamp ear under each wing beside the camera's ends; two hex pillars down to the carapace's
    front shoulders (M3 x 12 from inside into inserts). Printed top down."""
    bp = brow_planes()
    b = kit.hull_shell(bp, SKIN, open_planes=(0,))
    b = b.fuse(ear(1)).fuse(ear(-1))
    for sy in (1, -1):
        pil = kit.prism(kit.hexagon(4.6, 0, 0, 0), kit.plane((68.0, sy * 56.0, 159.0), (0, 0, 1), (1, 0, 0)), BROW_TOP - 0.6 - 159.0)
        b = b.fuse(pil.cut(kit.cyl((68.0, sy * 56.0, 158), (0, 0, 1), 4.6, 7.2)))
    lx, ly = base.LIDAR
    b = b.cut(kit.xy_prism(_octagon(HEAD_OUT + 0.4, lx, ly), HEAD_FRONT_Z - 2, BROW_TOP + 2))
    b = b.cut(kit.hull(carapace_planes()))
    return b.cut(lamp_window(1, 0.3)).cut(lamp_window(-1, 0.3)).clean()


def ear(sy):
    """A lamp ear under a brow wing, beside the camera's end: three walls, open below, chamfered."""
    y0, y1 = EAR_Y if sy > 0 else (-EAR_Y[1], -EAR_Y[0])
    prof = [(88.0, HEAD_FRONT_Z + 0.5), (BROW_WING, HEAD_FRONT_Z + 0.5), (BROW_WING, 156.0), (104.0, 150.0), (88.0, 150.0)]
    e = kit.xz_prism(prof, y0, y1)
    e = e.cut(kit.xz_prism([(89.2, HEAD_FRONT_Z + 1), (BROW_WING - 1.2, HEAD_FRONT_Z + 1), (BROW_WING - 1.2, 156.5), (103.5, 151.0),
                            (89.2, 151.0)], y0 + SKIN, y1 - SKIN))
    return e.cut(kit.box(89.2, BROW_WING - 1.2, y0 + SKIN, y1 - SKIN, 140.0, 151.5)).clean()


def lamp_window(sy, grow=0.0):
    y = sy * 89.3
    return kit.box(BROW_WING - 3.0, BROW_WING + 3.0, y - 3.2 - grow, y + 3.2 + grow, 159.0 - grow, 170.0 + grow)


def lamp(sy):
    y = sy * 89.3
    return kit.box(BROW_WING - 1.2, BROW_WING, y - 3.1, y + 3.1, 159.1, 169.9)


def pod_planes():
    return [PT((0, -1, 0), (0, POD_IN, 0)), PT((0, 0, -1), (0, 0, POD_BOT)), PT((0, 0, 1), (0, 0, POD_TOP)),
            PT((0, 1, 1), (0, 102.0, POD_TOP)), PT((0, 1, 0), (0, POD_OUT, 0)), PT((0, 1, -1), (0, POD_OUT, 94.0)),
            PT((1, 0, 0), (POD_X, 0, 0)), PT((-1, 0, 0), (-POD_X, 0, 0)),
            PT((1, 0, -1), (POD_X, 0, 98.0)), PT((-1, 0, -1), (-POD_X, 0, 98.0)),
            PT((1, 1, 0), (POD_X, 104.0, 0)), PT((-1, 1, 0), (-POD_X, 104.0, 0))]


def pod():
    """The left pod, the battery door: a hood open inside, a bottom flange carrying fender lips round both
    tyres, a hex window over the pack, a tab to the front deck post (M3 x 20), a tab behind the bulkhead
    (M3 x 10 through it into an insert)."""
    pp = pod_planes()
    p = kit.hull_shell(pp, SKIN, open_planes=(0,))
    p = p.cut(kit.box(-120, 120, POD_IN - 5, 92.0, POD_BOT - 1, POD_BOT + SKIN + 0.1))
    for ax in (72.0, -72.0):
        lip = kit.xz_prism(_arc(ax, FENDER_R, FENDER_R + 1.6, 56.0, 152.0) if ax > 0 else _arc(ax, FENDER_R, FENDER_R + 1.6, 28.0, 124.0), 94.0, POD_OUT)
        p = p.fuse(lip.cut(kit.hull(kit.hull_grow(pp, -0.6))))
    top = kit.plane((0, 0, POD_TOP - SKIN), (0, 0, 1), (1, 0, 0))
    cells = kit.hex_field(top, -4.0, 81.0, 104.0, 22.0, 6.0, 1.6, SKIN + 2)
    p = p.cut(cells)
    tab = kit.box(86.0, 98.0, 31.0, POD_IN + SKIN, 120.0, POD_TOP - SKIN + 0.2).cut(kit.cyl((92.0, 34.0, 110), (0, 0, 1), 3.4, 20))
    rear = kit.box(TAIL_X1 + 0.01, -POD_X + 0.5, 64.0, 72.0, 110.0, 122.0).cut(kit.cyl((TAIL_X1 - 1, 68.0, 117.0), (1, 0, 0), 4.6, 6.2))
    return kit.union(p, tab, rear).clean(), len(cells.Solids())


def _arc(ax, r0, r1, a0, a1, cz=40.0, n=24):
    """An arc band in (x, z) round the axle (ax, cz), from a0 to a1 degrees (0 = forward, 90 = up)."""
    out = [(ax + r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
           for i in range(n + 1)]
    inn = [(ax + r0 * math.cos(math.radians(a1 - (a1 - a0) * i / n)), cz + r0 * math.sin(math.radians(a1 - (a1 - a0) * i / n)))
           for i in range(n + 1)]
    return out + inn


def pod_stripe():
    """Orange band on the pod's upper chamfer, x -90 to 70: a 1 mm skin that follows the facet."""
    return kit.hull_skin(pod_planes(), 1.0, kit.box(-90.0, 70.0, 102.5, 120, 114.2, POD_TOP - 0.3), keep=(0,))


def tail():
    """The rear bulkhead: 2.4 mm, two M3 into the frame's rear blocks, the two switches, a honeycomb over
    the rear driver, hazard pockets, two tail-lamp windows, the buzzer ring and its knock-out grille, two
    insert bosses for the carapace's rear wall."""
    t, x0, x1 = 2.4, TAIL_X0, TAIL_X1
    pts = [(-62.0, 58.0), (62.0, 58.0), (74.0, 70.0), (74.0, 116.0), (66.0, BOT_Z - 0.2), (40.0, BOT_Z - 0.2),
           (40.0, 136.0), (-40.0, 136.0), (-40.0, BOT_Z - 0.2), (-66.0, BOT_Z - 0.2), (-74.0, 116.0), (-74.0, 70.0)]
    plate = kit.yz_prism(pts, x0, x1)
    inner = kit.plane((x1, 0, 0), (-1, 0, 0), (0, -1, 0))                  # local (-y, z), normal out of the robot
    holes = [kit.cyl((x0 - 1, sy * 57.0, 73.0), (1, 0, 0), 22.0, t + 2) for sy in (1, -1)]
    holes += [kit.cyl((x0 - 1, sy * 16.0, 114.0), (1, 0, 0), 3.4, t + 2) for sy in (1, -1)]
    holes += [kit.cyl((x0 - 1, sy * 68.0, 117.0), (1, 0, 0), 3.4, t + 2) for sy in (1, -1)]
    grille = kit.hex_field(inner, 0.0, 86.0, 44.0, 34.0, 5.6, 1.4, t)
    holes += [grille] + [lamp_slot(sy, 0.2) for sy in (1, -1)]
    for h in holes:
        plate = plate.cut(h)
    for sy in (1, -1):
        boss = kit.cyl((x1 - 0.01, sy * 30.0, 130.0), (1, 0, 0), 9.4, 6.0).cut(kit.cyl((x1 - 1, sy * 30.0, 130.0), (1, 0, 0), 4.6, 8))
        plate = plate.fuse(boss)
    ring = kit.cyl((x1 - 0.01, BUZZER[0], BUZZER[1]), (1, 0, 0), 14.8, 4.0).cut(kit.cyl((x1 - 1, BUZZER[0], BUZZER[1]), (1, 0, 0), 12.4, 6))
    plate = plate.fuse(ring)
    for k in range(7):                                                      # buzzer grille: blind, 0.4 mm skin
        r, a = (0.0 if k == 0 else 4.4), math.radians(60 * k + 30)
        plate = plate.cut(kit.cyl((x1 + 0.5, BUZZER[0] + r * math.cos(a), BUZZER[1] + r * math.sin(a)), (-1, 0, 0), 2.0, t + 0.1))
    return plate.clean(), len(grille.Solids())


def lamp_slot(sy, grow=0.0):
    return kit.box(TAIL_X0 - 1, TAIL_X1 + 1, sy * 62.0 - 6 - grow, sy * 62.0 + 6 + grow, 100.0 - grow, 106.0 + grow)


def tail_lamp(sy):
    return kit.box(TAIL_X0 - 0.6, TAIL_X1, sy * 62.0 - 5.8, sy * 62.0 + 5.8, 100.2, 105.8)


def tail_hazard(sy):
    pl = kit.plane((TAIL_X0, sy * 36.0, 73.0), (-1, 0, 0), (0, -1, 0))
    return base.hazard(pl, 11.6, 21.6, t=0.8, stripe=2.4)


def nose():
    """Black TPU bumper: a hollow box section on a tongue under the chassis (two M3 x 12 into nuts),
    hazard pockets in its face. A profile in (x, z) extruded across: it prints on its end."""
    outer = [(88.0, 50.4), (101.0, 50.4), (101.0, 35.0), (105.0, 31.0), (118.0, 31.0), (122.0, 35.0), (122.0, 56.0),
             (118.0, 60.0), (101.0, 60.0), (101.0, 53.8), (88.0, 53.8)]
    inner = [(104.0, 37.0), (107.0, 34.0), (116.8, 34.0), (119.0, 36.2), (119.0, 54.8), (116.8, 57.0), (104.0, 57.0)]
    n = kit.xz_prism(outer, -56.0, 56.0).cut(kit.xz_prism(inner, -53.0, 60.0))
    n = n.cut(kit.box(80, 101.5, 50.0, 60, 40, 60)).cut(kit.box(80, 101.5, -60, -50.0, 40, 60))
    for x, y in base.NOSE_SCREWS:
        n = n.cut(kit.cyl((x, y, 40.0), (0, 0, 1), 3.4, 20))
    return n.clean()


def nose_hazard(sy):
    pl = kit.plane((122.0, sy * 32.0, 45.5), (1, 0, 0), (0, 1, 0))
    return base.hazard(pl, 21.6, 12.6, t=0.8, stripe=2.6)
