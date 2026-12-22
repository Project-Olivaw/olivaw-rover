"""Concept A, EXPEDITION: the chin with the OLED eye, the hub caps, the mast, the cable loop and the
livery inlays. Numbers are mm in the robot frame; the left side is drawn.
"""
import math

import cadquery as cq
from shapely.geometry import LineString

import a_parts as ap
import base
import kit

CHIN_T = 2.0
CHIN_Y = 68.0
CHIN_LINE = [(118.0, 60.4), (118.0, 80.0), (104.0, 112.0), (100.0, 112.0)]   # outer face, bottom to top
EYE_AT = (111.0, 96.0)                                                       # on the facet, 50 % up


def eye_plane():
    (x1, z1), (x2, z2) = CHIN_LINE[1], CHIN_LINE[2]
    L = math.hypot(x2 - x1, z2 - z1)
    n = ((z2 - z1) / L, 0.0, -(x2 - x1) / L)
    return kit.plane((EYE_AT[0], 0.0, EYE_AT[1]), n, (0, -1, 0))


def chin():
    """White PLA+ chin under the camera: a vertical lower face on the bumper, a 66 degree facet with the
    OLED eye's window (the module's pins point down, into the free space over the bumper), slots over
    the front driver. Its top flange stands 2 mm in front of the upper deck. Prints on its end."""
    pts = LineString(CHIN_LINE).buffer(CHIN_T, single_sided=True, join_style=2).exterior.coords[:-1]
    c = kit.xz_prism(list(pts), -CHIN_Y, CHIN_Y)
    if c.BoundingBox().xmax > CHIN_LINE[0][0] + 0.1:     # the buffer's side: keep the plate behind the line
        pts = LineString(CHIN_LINE).buffer(-CHIN_T, single_sided=True, join_style=2).exterior.coords[:-1]
        c = kit.xz_prism(list(pts), -CHIN_Y, CHIN_Y)
    for sy in (1, -1):
        c = c.intersect(kit.hull([kit.plane_through((1, sy, 0), (118.0, sy * (CHIN_Y - 8.0), 0))]))
    pl = eye_plane()
    _, window, _, _ = base.oled(pl)
    c = c.cut(window).cut(base.oled_pocket(pl))
    front = kit.plane((118.0 - CHIN_T, 0, 0), (1, 0, 0), (0, 1, 0))
    for sy in (1, -1):
        c = c.cut(kit.slot_field(front, sy * 40.0, 70.0, 3, 5.0, 26.0, 2.6, CHIN_T, along_x=True))
    return c.clean()


def chin_fangs():
    """Two orange chevrons raised 1 mm on the chin's lower face (glued), one each side of the eye."""
    out = []
    for sy in (1, -1):
        pts = [(sy * 14.0, 62.0), (sy * 22.0, 62.0), (sy * 30.0, 78.5), (sy * 22.0, 78.5)]
        out.append(kit.yz_prism(pts, 118.0, 119.0))
    return kit.union(*out)


def hub_cap():
    """Front left hub cap, orange PLA+: a hexagon (corners on the wheel's three pilot holes), six spokes,
    six windows, a raised hex boss with a socket, a rim, the screw seats countersunk."""
    pl = base.cap_plane()
    hexo = kit.hexagon(36.0, rot=90.0)
    disc = kit.prism(hexo, pl, 2.0)
    rim = kit.prism(hexo, kit.plane(pl.toWorldCoords((0, 0, 2.0)).toTuple(), (0, 1, 0), (1, 0, 0)), 1.6, ch_top=0.8,
                    holes=[kit.hexagon(32.0, rot=90.0)])
    boss = kit.prism(kit.hexagon(10.5, rot=0.0), kit.plane(pl.toWorldCoords((0, 0, 2.0)).toTuple(), (0, 1, 0), (1, 0, 0)), 4.0, ch_top=1.2)
    cap = kit.union(disc, rim, boss)
    for i in range(6):                                                    # windows between the spokes
        a0, a1 = math.radians(90 + 60 * i + 9), math.radians(90 + 60 * (i + 1) - 9)
        tri = [(12.0 * math.cos(a0), 12.0 * math.sin(a0)), (27.0 * math.cos(a0), 27.0 * math.sin(a0)),
               (27.0 * math.cos(a1), 27.0 * math.sin(a1)), (12.0 * math.cos(a1), 12.0 * math.sin(a1))]
        cap = cap.cut(kit.prism(tri, kit.plane(pl.toWorldCoords((0, 0, -1)).toTuple(), (0, 1, 0), (1, 0, 0)), 5))
    cap = cap.cut(kit.prism(kit.hexagon(3.5, rot=0.0), kit.plane(pl.toWorldCoords((0, 0, 3.0)).toTuple(), (0, 1, 0), (1, 0, 0)), 4))
    for a in base.CAP_SCREW_DEG:
        x, y = base.CAP_SCREW_R * math.cos(math.radians(a)), base.CAP_SCREW_R * math.sin(math.radians(a))
        cap = cap.cut(kit.cyl(pl.toWorldCoords((x, y, -1)).toTuple(), (0, 1, 0), 2.4, 6))
        cap = cap.cut(kit.cyl(pl.toWorldCoords((x, y, 2.0)).toTuple(), (0, 1, 0), 4.4, 4))
    return cap.clean()


MAST_AT = (-86.0, 86.0)


def mast():
    """Black TPU whip on the left pod's rear: a hexagonal rod in a socket, printed lying on a flat."""
    x, y = MAST_AT
    rod = kit.prism(kit.hexagon(2.6, x, y, 0.0), kit.plane((0, 0, ap.POD_TOP - 5.0), (0, 0, 1), (1, 0, 0)), 176.0 - ap.POD_TOP + 5.0)
    return rod.clean()


def mast_socket():
    x, y = MAST_AT
    s = kit.prism(kit.hexagon(5.0, x, y, 0.0), kit.plane((0, 0, ap.POD_TOP - 6.0), (0, 0, 1), (1, 0, 0)), 12.0, ch_top=2.0)
    return s.cut(kit.prism(kit.hexagon(2.75, x, y, 0.0), kit.plane((0, 0, ap.POD_TOP - 5.2), (0, 0, 1), (1, 0, 0)), 20))


def mast_tip():
    """Red PETG tip: a hexagonal bicone, the rod's end in a socket."""
    x, y = MAST_AT
    z0 = 176.0 - 3.0
    low = kit.loft([(z0, kit.hexagon(2.0, x, y, 0.0)), (z0 + 3.0, kit.hexagon(4.2, x, y, 0.0))])
    up = kit.loft([(z0 + 3.0, kit.hexagon(4.2, x, y, 0.0)), (z0 + 6.0, kit.hexagon(4.2, x, y, 0.0)), (z0 + 9.0, kit.hexagon(1.2, x, y, 0.0))])
    tip = kit.union(low, up)
    return tip.cut(kit.prism(kit.hexagon(2.75, x, y, 0.0), kit.plane((0, 0, z0 - 1), (0, 0, 1), (1, 0, 0)), 4.0))


def head_band():
    """Orange band round the head's back and sides, 1 mm, z 172 to 177 (stops before the camera)."""
    lx, ly = base.LIDAR
    o = kit.xy_prism(ap._octagon(ap.HEAD_OUT + 1.0, lx, ly), 171.5, 176.5)
    band = o.cut(kit.xy_prism(ap._octagon(ap.HEAD_OUT, lx, ly), 170, 180))
    return band.cut(kit.box(58.0, 130.0, -100, 100, 160, 190)).clean()


def brow_strip():
    """Ice-blue light strip on the brow's left chevron facet (the depth camera's eye is on the right)."""
    n = kit.V(94.0, 11.0, 94.0).normalized()
    x = 116.0
    y = (ap.BROW_NOSE - x) * ap.EAR_Y[1] / (ap.BROW_NOSE - ap.BROW_WING)
    pl = kit.plane((x - 1.0, y, ap.HEAD_FRONT_Z + 2.6), n.toTuple(), kit.V(-11.0, 94.0, 0).normalized().toTuple())
    return kit.prism(kit.chamfered_rect(16.0, 1.0, 0.8), pl, 0.8)


def brow_chevron():
    """Orange chevron on the brow's top, pointing forward, 0.8 mm (glued)."""
    pts = [(115.0, 0.0), (94.0, 44.0), (86.0, 44.0), (105.0, 0.0), (86.0, -44.0), (94.0, -44.0)]
    return kit.xy_prism(pts, ap.BROW_TOP, ap.BROW_TOP + 0.8)


def crown_band():
    """Orange band along the left of the crown and down the rear chamfer, 1 mm (glued)."""
    cut = kit.box(-120.0, ap.SPLIT_X - 0.4, 28.0, 40.0, 150.0, 180.0)
    return kit.hull_skin(ap.carapace_planes(), 1.0, cut, keep=(0, 1))


def pod_tip():
    """Red tip on the pod's front corner facet: a 1 mm plate on the plan chamfer."""
    n = (1 / math.sqrt(2), 1 / math.sqrt(2), 0.0)
    pl = kit.plane((ap.POD_X - 4.0, 108.0, 105.0), n, (0, 0, 1))
    return kit.prism(kit.chamfered_rect(6.0, 3.6, 1.2), pl, 1.0)


def cable():
    """Split-loom loop from the head's right side down into the carapace's connector window (bought)."""
    ctrl = [(4.0, -40.0, 176.0), (-2.0, -58.0, 172.0), (-6.0, -72.0, 158.0), (-14.0, -68.0, 146.0), (-20.0, -60.0, 140.0)]
    return kit.sleeve(ctrl, 6.0)


def tag(text, cap, at, side):
    """A black tag plate (1.6 mm, cut corners) with raised orange letters (0.6 mm, a pause), glued on a
    carapace side. Returns (plate, letters, flat solid): plate and letters placed; flat lies face up."""
    sy = 1 if side > 0 else -1
    pl = kit.plane(at, (0, sy, 0), (-sy, 0, 0))
    top = kit.plane((kit.V(*at) + kit.V(0, sy * 1.6, 0)).toTuple(), (0, sy, 0), (-sy, 0, 0))
    letters, w, h = base.stencil(text, cap, top, 0.6)
    hw, hh, c = w / 2 + 4.0, h / 2 + 3.0, 2.5
    plate = kit.prism([(-hw + c, -hh), (hw, -hh), (hw, hh - c), (hw - c, hh), (-hw, hh), (-hw, -hh + c)], pl, 1.6)
    base.note_text(text, cap)
    whole = plate.fuse(letters).clean()
    return plate, letters, base.on_bed(whole, (0, -sy, 0))
