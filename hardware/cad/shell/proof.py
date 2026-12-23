"""Geometry the checks measure with: the camera's view, the tyres' swept cylinders, the battery's way out,
overhangs, letter strokes, screw shanks and hex keys."""
import math

import cadquery as cq
import refs
from layout import ASTRA_PIVOT_Z, ASTRA_X, AXLE_X, WHEEL_R, WHEEL_W, WHEEL_Y

from shell.dims import SH

FOV_H, FOV_V, FOV_RANGE = 66.1, 49.5, 600.0     # widest published Astra Pro fields of view [measure]
BRIDGE = 5.0                                    # a strip no wider than this bridges cleanly, however long
BAT_LIFT_Z, BAT_BACK = 86.0, 15.0               # a pack is lifted to this height, slid back this far, then out sideways


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def hit(a, b):
    """Shared volume, mm3."""
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmin > bb.xmax or bb.xmin > ba.xmax or ba.ymin > bb.ymax or bb.ymin > ba.ymax or ba.zmin > bb.zmax or bb.zmin > ba.zmax:
        return 0.0
    return a.intersect(b).Volume()


def _turn(deg):
    pivot = cq.Location(cq.Vector(ASTRA_X, 0, ASTRA_PIVOT_Z))
    return pivot * cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), deg) * pivot.inverse


def camera_at(deg, cradle):
    return [("ref_astra_1", refs.astra(deg).shape), ("astra_cradle_1", cradle.moved(_turn(deg)))]


def frustum(deg):
    b = refs.astra(deg)
    o = b.part.point("optical", b.at)
    t = b.at.wrapped.Transformation()

    def axis(x, y, z):
        v = cq.Vector(x, y, z).wrapped.Transformed(t)
        return cq.Vector(v.X(), v.Y(), v.Z())
    fwd, left, up = axis(1, 0, 0), axis(0, 1, 0), axis(0, 0, 1)
    th, tv = math.tan(math.radians(FOV_H / 2)), math.tan(math.radians(FOV_V / 2))

    def rect(d):
        c = o + fwd * d
        return cq.Wire.makePolygon([c + left * (sx * th * d) + up * (sy * tv * d)
                                    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))], close=True)
    return cq.Solid.makeLoft([rect(1.0), rect(FOV_RANGE)], True)


def tyres():
    out = []
    for n, x, side in (("fl", AXLE_X, 1), ("rl", -AXLE_X, 1), ("fr", AXLE_X, -1), ("rr", -AXLE_X, -1)):
        y0 = side * WHEEL_Y - WHEEL_W / 2
        out.append((n, cq.Solid.makeCylinder(WHEEL_R, WHEEL_W, cq.Vector(x, y0, WHEEL_R), cq.Vector(0, 1, 0))))
    return out


def battery_path(bb):
    """Lift, slide back, take it out sideways over the wheels: the boxes the pack sweeps."""
    zt = bb.zmax + BAT_LIFT_Z - bb.zmin
    y0, y1 = bb.ymin, bb.ymax
    far = (y0, 260.0) if y0 > 0 else (-260.0, y1)
    return [box(bb.xmin, bb.xmax, y0, y1, bb.zmax, zt),
            box(bb.xmin - BAT_BACK, bb.xmax, y0, y1, BAT_LIFT_Z, zt),
            box(bb.xmin - BAT_BACK, bb.xmax - BAT_BACK, far[0], far[1], BAT_LIFT_Z, zt)]


def overhangs(shape):
    """(biggest face looking down steeper than 44 degrees off the bed and wider than BRIDGE, its centre)."""
    big, where = 0.0, None
    for f in shape.Faces():
        c = f.Center()
        if c.z < 0.05:
            continue
        try:
            n = f.normalAt()
        except Exception:                       # a degenerate face has no normal
            continue
        longest = max(e.Length() for e in f.Edges())
        if n.z < -0.72 and f.Area() / longest > BRIDGE and f.Area() > big:
            big, where = f.Area(), tuple(round(v, 1) for v in c.toTuple())
    return big, where


def thin_strokes(text, cap):
    """Glyphs that break or vanish when half the thinnest allowed stroke is taken off each side."""
    from shell import marks
    from shell.glyphs import outline
    g = outline(text, cap / marks.CAP_PER_EM, marks.FONT)
    bad = []
    for p in getattr(g, "geoms", [g]):
        q = p.buffer(-SH["stroke_min_mm"] / 2)
        if q.is_empty or len(getattr(q, "geoms", [q])) > 1:
            bad.append(round(p.bounds[0], 1))
    return bad


def shank(f):
    """An M3 screw below its head, a little under size so that a clearance hole shows no contact."""
    s, n = cq.Vector(*f["seat"]), cq.Vector(*f["out"])
    return cq.Solid.makeCylinder(1.45, f["length"], s, -n)


def head(f):
    s, n = cq.Vector(*f["seat"]), cq.Vector(*f["out"])
    return cq.Solid.makeCylinder(2.85, 1.6, s + n * 0.02, n)


def key(f):
    """The room of a 2 mm hex key over the head."""
    s, n = cq.Vector(*f["seat"]), cq.Vector(*f["out"])
    return cq.Solid.makeCylinder(1.5, f["reach"], s + n * 1.7, n)
