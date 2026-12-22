"""The front: a black TPU nose screwed to the chassis (sacrificial, as the sketch entry asks) and a
glacis in two halves that rises from the nose to the upper deck, under the camera.

Nose: two M3 x 12 from the top of the chassis (holes printed.NOSE_SCREWS) into nuts pushed into
pockets from below. Glacis: each half's bottom edge sits in a groove in the nose; its top flange lies
on the upper deck over a front post, under the side rail's front boss, and the post's top screw
(M3 x 20 instead of M3 x 8) clamps all three."""
import cadquery as cq
from layout import CH_Z0, NOSE_SCREWS, POSTS, UP_Z1

from shell.geom import T, box, cut, fuse, mirror, prism_xz, vgroove

# glacis: outer face of the left half, a parallelogram (front view: a shallow ridge on the centre line)
GA = (124.0, 0.0, 74.4)          # bottom, on the centre line (sits in the nose's groove)
GB = (104.0, 0.0, 117.5)         # top, on the centre line
GC = (102.0, 62.0, 114.0)        # top, outer corner
GD = tuple(GA[i] + GC[i] - GB[i] for i in range(3))
SINK = 2.5                       # the bottom edge goes this far into the nose
NOSE_Y = 62.0
NOSE_TOP = 74.4
TONGUE = (86.0, 98.4, 44.0, CH_Z0 - 0.2, 51.0)    # x0, x1, z0, z1, half width: under the chassis
FLANGE = (86.0, 106.0, 29.0, 40.0)               # x0, x1, y0, y1 of the left half's flange on the deck
FLANGE_T = 2.5
POST = next(p for p in POSTS if p[0] > 0 and p[1] > 0)    # the front left post, (92, 34)


def _v(p):
    return cq.Vector(*p)


def _facet_normal():
    n = (_v(GB) - _v(GA)).cross(_v(GC) - _v(GB))
    n = n.normalized()
    return n if n.x > 0 else -n                 # outwards: forwards and up


def _facet(extra_out=0.0, extra_in=0.0):
    """The left facet, its bottom edge sunk SINK into the nose, thickness T (+ clearances)."""
    n = _facet_normal()
    down = (_v(GA) - _v(GB)).normalized()
    pts = [_v(GB), _v(GC), _v(GD) + down * SINK, _v(GA) + down * SINK]
    pts = [p + n * extra_out for p in pts]
    face = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
    return cq.Solid.extrudeLinear(face, -n * (T + extra_out + extra_in))


def _beyond(point, n):
    """Everything on the outer side of the plane through `point` with normal n."""
    pl = cq.Plane(origin=point, xDir=n.cross(cq.Vector(0, 0, 1)).normalized() if abs(n.z) < 0.99 else (1, 0, 0), normal=n)
    return cq.Workplane(pl).rect(2000, 2000).extrude(1000).val()


def glacis_left():
    n = _facet_normal()
    facet = _facet()
    x0, x1, y0, y1 = FLANGE
    flange = box(x0, x1, y0, y1, UP_Z1, UP_Z1 + FLANGE_T)
    ribs = [box(98.6, x1, y, y + 2.0, 104.0, UP_Z1 + FLANGE_T) for y in (y0 + 1.0, y1 - 3.0)]
    body = fuse([facet, flange, *ribs])
    body = body.cut(_beyond(_v(GB), n))                        # nothing in front of the outer face
    body = body.cut(box(60.0, 140.0, -10.0, 0.1, 40.0, 130.0))    # a 0.2 mm seam on the centre line
    up = (_v(GB) - _v(GA)).normalized() * 14.0                    # a panel line 14 mm up the facet
    body = body.cut(vgroove((_v(GA) + up).toTuple(), (_v(GD) + up).toTuple(), n.toTuple()))
    hole = cq.Solid.makeCylinder(1.7, 20.0, cq.Vector(POST[0], POST[1], UP_Z1 - 5))
    return cut(body, [hole])


def glacis(side):
    g = glacis_left()
    return g if side > 0 else mirror(g)


def nose():
    """TPU 95A. Side profile extruded across, front corners chamfered in plan, the top falling to the
    sides with the glacis' bottom edge, a groove for that edge, the tongue under the chassis."""
    x0, x1, z0, z1, hw = TONGUE
    prof = [(x1, 44.0), (110.0, 44.0), (128.0, 62.0), (128.0, 70.0), (125.0, NOSE_TOP + 2.0), (x1, NOSE_TOP + 2.0)]
    body = prism_xz(prof, -NOSE_Y, NOSE_Y)
    for s in (1, -1):                                          # plan chamfers at the front corners
        c = [(116.0, s * NOSE_Y), (140.0, s * NOSE_Y), (140.0, s * (NOSE_Y - 24.0))]
        w = cq.Wire.makePolygon([cq.Vector(x, y, 30.0) for x, y in c], close=True)
        body = body.cut(cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, 60)))
    groove = _facet(extra_out=0.3, extra_in=0.3)
    for side in (1, -1):                                       # top follows the glacis' bottom edges
        a = _v(GA)
        d = cq.Vector(GD[0], side * GD[1], GD[2])
        w = cq.Wire.makePolygon([a, d, d + cq.Vector(0, 0, 30), a + cq.Vector(0, 0, 30)], close=True)
        face = cq.Face.makeFromWires(w)
        slab = cq.Solid.extrudeLinear(face, cq.Vector(-60, 0, 0)).fuse(cq.Solid.extrudeLinear(face, cq.Vector(20, 0, 0)))
        body = body.cut(slab).cut(groove if side > 0 else mirror(groove))
    tongue = box(x0, x1 + 0.5, -hw, hw, z0, z1)
    body = fuse([body, tongue])
    # hollow from the top under the glacis, where it does not show: a 3 mm floor, 6 mm side walls,
    # the solid front block behind the groove, open at the back; the tongue hollowed between its screws
    pocket = box(x0 + 3.0, x1 + 0.1, -38.0, 38.0, z0 + 3.0, z1 + 1.0).fuse(box(x1, 116.0, -56.0, 56.0, z0 + 3.0, 90.0))
    cuts = [pocket]
    for x, y in NOSE_SCREWS:
        cuts.append(cq.Solid.makeCylinder(1.7, 20.0, cq.Vector(x, y, z0 - 1)))
        cuts.append(cq.Workplane("XY").polygon(6, 5.7 / 0.866).extrude(4.6).translate((x, y, z0 - 0.01)).val())
    return cut(body, cuts)
