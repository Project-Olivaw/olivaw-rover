"""The nose: a white glacis of four facets on a sharp ridge, standing on a black TPU splitter. Its flange lies on
the upper deck under the wings' front tabs (the front posts' screws hold both), its foot takes two M3 up through the
splitter. The left facet frames the optional OLED eye. Printed top edge down."""
import math

import cadquery as cq
from layout import NOSE_SCREWS, POSTS, UP_Z1

from shell import kit
from shell.dims import EYE, INLAY, INSERT_D, INSERT_L, M3_HEAD, M3_HOLE, NOSE, WALL

PT, V = kit.plane_through, cq.Vector
Z0, Z1 = NOSE["base_z_mm"], NOSE["top_z_mm"]
R0, R1 = V(NOSE["ridge_mm"][0], 0, Z0), V(NOSE["ridge_mm"][1], 0, Z1)
BACK_X = 100.2                              # 2 mm in front of the decks
SP_Z0, SP_WALL = NOSE["splitter_z0_mm"], 1.6
SX, SY = NOSE["screw_xy_mm"]
SEAT_Z = Z0 + 5.6 - 12.0                    # head of the M3 x 12 inside the splitter's pillar
NUT_Z = 46.2                                # underside of the nuts in the splitter's tongue


def corner(sy):
    x, y = NOSE["corner_mm"]
    return V(x, sy * y, Z0)


def normal(sy):
    """Outward normal of the front facet on side sy."""
    n = (R1 - R0).cross(corner(sy) - R0)
    return (n if n.x > 0 else -n).normalized()


def on_facet(sy, y, z):
    n = normal(sy)
    return V((n.dot(R0) - n.y * y - n.z * z) / n.x, y, z)


def side_normal(sy):
    a, b = corner(sy), V(NOSE["side_mm"][0], sy * NOSE["side_mm"][1], Z0)
    n = (b - a).cross(on_facet(sy, sy * NOSE["side_top_y_mm"], Z1) - a)
    return (n if n.x > 0 else -n).normalized()


def planes():
    s = [PT((-1, 0, 0), (BACK_X, 0, 0)), PT((0, 0, -1), (0, 0, Z0)), PT((0, 0, 1), (0, 0, Z1))]
    s += [PT((0, sy, 0), (0, sy * NOSE["side_mm"][1], 0)) for sy in (1, -1)]
    s += [PT(normal(sy).toTuple(), R0.toTuple()) for sy in (1, -1)]
    s += [PT(side_normal(sy).toTuple(), corner(sy).toTuple()) for sy in (1, -1)]
    return s


def facet_plane(sy, y, z):
    """Plane on a front facet: local x level, to the reader's right as seen from the front; local y up the slope."""
    n = normal(sy)
    xd = V(-n.y, n.x, 0).normalized()
    return kit.plane(on_facet(sy, y, z).toTuple(), n.toTuple(), xd.toTuple())


def _down(pl, d):
    return kit.plane(pl.toWorldCoords((0, 0, d)).toTuple(), pl.zDir.toTuple(), pl.xDir.toTuple())


# ---------------------------------------------------------------- the optional OLED eye
def eye():
    """dict: module (bought, as a block), glass, screen (for the pictures), window and pocket cutters, bezel, blank.
    The glass sits 1.2 mm behind the facet; foam tape holds the module; its pins point down."""
    pl = facet_plane(1, *NOSE["eye_yz_mm"])
    (bw, bh, bt), (gw, gh, gt), (aw, ah), (pw, ph, pt) = EYE["board_mm"], EYE["glass_mm"], EYE["active_mm"], EYE["pins_mm"]
    rect = lambda w, h, cy=0.0, c=0.01: kit.chamfered_rect(w / 2, h / 2, c, 0.0, cy)  # noqa: E731
    face = -1.2
    glass = kit.prism(rect(gw, gh, 1.6), _down(pl, face - gt), gt)
    board = kit.prism(rect(bw, bh), _down(pl, face - gt - bt), bt)
    pins = kit.prism(rect(pw, ph, 2.5 - bh / 2), _down(pl, face - gt - bt - pt), pt)
    window = kit.prism(rect(aw + 1.2, ah + 1.2, 0.0, 1.2), _down(pl, -8.0), 12.0)
    pocket = kit.prism(rect(bw + 0.8, bh + 0.8, 0.0, 0.5), _down(pl, face - 7.0), 7.0)
    out = kit.offset_poly(rect(aw + 1.2, ah + 1.2, 0.0, 1.2), 4.2)
    hole = rect(aw + 1.2, ah + 1.2, 0.0, 1.2)
    bezel = kit.prism(out, pl, 2.2, ch_top=1.0, holes=[hole])
    return dict(module=kit.union(glass, board, pins), glass=glass, window=window, pocket=pocket, bezel=bezel,
                blank=kit.prism(out, pl, WALL, ch_top=0.6), normal=normal(1),
                screen=kit.prism(kit.chamfered_rect(3.8, 3.0, 1.4), _down(pl, face + 0.02), 0.3))


def glacis():
    solid = kit.hull(planes())
    g = kit.hull_shell(planes(), WALL, open_planes=(0, 1, 2))
    e, ft = eye(), NOSE["flange_mm"]
    pl = facet_plane(-1, -24.0, 97.0)
    g = g.cut(kit.hex_field(kit.plane(pl.origin.toTuple(), (-pl.zDir).toTuple(), pl.xDir.toTuple()), 0, 0, 31.0, 28.0, 5.6, 1.5, WALL + 1))
    px, py = POSTS[0]
    for sy in (1, -1):
        a, b = sorted((sy * 29.4, sy * 40.0))
        inside = solid.fuse(kit.box(80, BACK_X, -60, 60, UP_Z1, Z1))
        flange = kit.box(px - 5.5, 130, a, b, UP_Z1 + 0.01, Z1)                  # on the deck, over the post's hole
        g = g.fuse(flange.intersect(inside)).cut(kit.cyl((px, sy * py, UP_Z1 - 2), (0, 0, 1), M3_HOLE, 6))
        lug = kit.revolved([(0, 0), (4.5, 0), (4.5, 7.4), (0, 11.9)], kit.plane((SX, sy * SY, Z0), (0, 0, 1), (1, 0, 0)))
        web = kit.xz_prism([(SX - 1, Z0), (SX - 1, Z0 + 12.0), (SX + 24, Z0 + 37.0), (SX + 24, Z0)], sy * SY - 1.6, sy * SY + 1.6)
        g = g.fuse(lug.fuse(web).intersect(solid)).cut(kit.cyl((SX, sy * SY, Z0 - 1), (0, 0, 1), INSERT_D, INSERT_L + 1))
    return g.cut(e["pocket"]).cut(e["window"]).clean()


def slash():
    """Orange slash on the left front facet, falling towards the ridge."""
    return kit.prism([(-15.0, 8.0), (-6.0, 8.0), (13.0, -8.0), (4.0, -8.0)][::-1], facet_plane(1, 29.0, 65.5), INLAY)


# ---------------------------------------------------------------- the splitter
def splitter_outline():
    (cx, cy), (sx, sy) = NOSE["corner_mm"], NOSE["side_mm"]
    return [(BACK_X - 0.6, -sy), (sx + 1.6, -sy), (cx + 2.0, -cy - 0.6), (R0.x + 3.5, 0.0), (cx + 2.0, cy + 0.6), (sx + 1.6, sy), (BACK_X - 0.6, sy)]


def splitter():
    """Black TPU: a tray under the glacis with a wedge tongue under the chassis (two M3 x 12 from the top of the
    chassis into nuts), two pillars for the screws up into the glacis. Bottom down."""
    out = splitter_outline()
    top = Z0 - 0.2
    body = kit.xy_prism(out, SP_Z0, top)
    under = []
    for (ax, ay), (bx, by) in zip(out[1:5], out[2:6]):                     # 45 degrees under the four front faces
        n = V(by - ay, ax - bx, 0).normalized()
        under.append(PT((n.x, n.y, -1.0), (ax - 2.4 * n.x, ay - 2.4 * n.y, SP_Z0)))
    s = body.intersect(kit.hull(under))
    s = s.cut(kit.xy_prism(kit.offset_poly(out, -SP_WALL), SP_Z0 + SP_WALL, top + 5))
    for y in (-24.0, -12.0, 0.0, 12.0, 24.0):                              # slots in the floor: lighter, and dirt falls out
        s = s.cut(kit.xy_prism(kit.chamfered_rect(9.0, 4.0, 2.0, 112.0, y), SP_Z0 - 1, SP_Z0 + SP_WALL + 1))
    x0 = BACK_X - 0.6
    s = s.fuse(kit.xz_prism([(x0 + 0.5, SP_Z0 + 2.4), (x0 + 0.5, 53.8), (87.5, 53.8), (87.5, 50.8), (x0, SP_Z0 + 2.4)], -51.6, 51.6)
              .cut(kit.box(0, 200, -39.0, 39.0, 0, 100)))
    for sy in (1, -1):
        s = s.fuse(kit.cyl((SX, sy * SY, SP_Z0 + 1), (0, 0, 1), 10.4, top - SP_Z0 - 1))
        s = s.cut(kit.cyl((SX, sy * SY, SP_Z0 - 1), (0, 0, 1), M3_HOLE, 40)).cut(kit.cyl((SX, sy * SY, SP_Z0 - 1), (0, 0, 1), M3_HEAD + 0.8, SEAT_Z - SP_Z0 + 1))
    for x, y in NOSE_SCREWS:
        s = s.cut(kit.cyl((x, y, 30), (0, 0, 1), M3_HOLE, 40))
        s = s.cut(kit.xy_prism(kit.hexagon(5.6 / math.sqrt(3), x, y, 30.0), 30, NUT_Z + 2.4))
    return s.clean()


def nose_hazard():
    """Diagonal bars in orange on the splitter's left front face."""
    p, q = splitter_outline()[3], splitter_outline()[4]
    d = V(q[0] - p[0], q[1] - p[1], 0).normalized()
    n = V(d.y, -d.x, 0)
    mid = V((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (SP_Z0 + 2.4 + Z0) / 2)
    return hazard(kit.plane(mid.toTuple(), n.toTuple(), d.toTuple()), 30.0, 8.6), n


def hazard(pl, w, h, t=0.8, stripe=2.6, frame=1.2):
    """A framed panel w x h with 45 degree slots: the black part behind shows through as the dark bars."""
    hw, hh, c = w / 2, h / 2, 1.2
    plate = kit.prism([(-hw + c, -hh), (hw, -hh), (hw, hh - c), (hw - c, hh), (-hw, hh), (-hw, -hh + c)], pl, t)
    keep = kit.prism(kit.chamfered_rect(hw - frame, hh - frame, 0.01), _down(pl, -0.5), t + 1)
    k = -w - h
    while k < w + h:
        q = [(k - hh, -hh - 1), (k + stripe - hh, -hh - 1), (k + stripe + hh + 1, hh + 1), (k + hh + 1, hh + 1)]
        plate = plate.cut(kit.prism(q, _down(pl, -0.5), t + 1).intersect(keep))
        k += 2 * stripe
    return plate.clean()
