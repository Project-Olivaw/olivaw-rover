"""Geometry helpers of the Vector shell (from the concept's kit, docs/design/work/shell-v2/kit.py): faceted
bodies cut by planes, chamfered prisms, lattices, slots, lettering. Plain CadQuery solids in the robot frame
(x forward, y left, z up, mm). No numbers about the robot live here.
"""
import math

import cadquery as cq

V = cq.Vector


# ---------------------------------------------------------------- polygons (2D, counter-clockwise)
def ccw(pts):
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return pts if a > 0 else pts[::-1]


def offset_poly(pts, d):
    """Offset a convex counter-clockwise polygon by d (outwards if d > 0), mitred corners, same
    vertex count and order (so two offsets of one polygon loft cleanly)."""
    pts, n, out = ccw(list(pts)), len(pts), []
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L               # outward normal of a ccw edge
        lines.append(((x0 + nx * d, y0 + ny * d), (x1 - x0, y1 - y0)))
    for i in range(n):
        (p, u), (q, v) = lines[i - 1], lines[i]
        den = u[0] * v[1] - u[1] * v[0]
        if abs(den) < 1e-9:
            out.append(q)
            continue
        t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den
        out.append((p[0] + u[0] * t, p[1] + u[1] * t))
    return out


def chamfered_rect(hx, hy, c, cx=0.0, cy=0.0):
    """Rectangle +-hx, +-hy round (cx, cy) with its four corners cut c at 45 degrees (an octagon)."""
    c = min(c, hx * 0.99, hy * 0.99)
    p = [(hx, -hy + c), (hx, hy - c), (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c), (-hx + c, -hy), (hx - c, -hy)]
    return [(cx + x, cy + y) for x, y in p]


def hexagon(r, cx=0.0, cy=0.0, rot=0.0):
    """Regular hexagon, r across the corners / 2, a corner at angle rot (degrees)."""
    return [(cx + r * math.cos(math.radians(rot + 60 * i)), cy + r * math.sin(math.radians(rot + 60 * i))) for i in range(6)]


# ---------------------------------------------------------------- placing 2D work in 3D
def plane(origin, normal, xdir):
    return cq.Plane(origin=V(*origin), xDir=V(*xdir), normal=V(*normal))


def wire(pts, pl=None, z=0.0):
    pl = pl or cq.Plane.XY()
    return cq.Wire.makePolygon([pl.toWorldCoords((x, y, z)) for x, y in pts], close=True)


def prism(pts, pl, t, ch_top=0.0, ch_bot=0.0, holes=()):
    """Polygon `pts` (plane coordinates) extruded t along the plane's normal, with 45-degree chamfers
    of ch_top on the far face and ch_bot on the near one. holes: more polygons cut through."""
    parts, z = [], 0.0
    if ch_bot > 0:
        parts.append(cq.Workplane(pl).polyline(offset_poly(pts, -ch_bot)).close().extrude(ch_bot, taper=-45).val())
        z = ch_bot
    body_t = t - ch_top - ch_bot
    parts.append(cq.Workplane(pl).workplane(offset=z).polyline(pts).close().extrude(body_t).val())
    if ch_top > 0:
        parts.append(cq.Workplane(pl).workplane(offset=z + body_t).polyline(pts).close().extrude(ch_top, taper=45).val())
    s = union(*parts)
    for h in holes:
        s = s.cut(cq.Workplane(pl).workplane(offset=-1).polyline(h).close().extrude(t + 2).val())
    return s


def revolved(profile, pl, cx=0.0, cy=0.0):
    """A turned part: `profile` is [(r, h)] (radius, height along the plane's normal), revolved round
    the normal through (cx, cy). Lens bezels, joint discs, sockets."""
    o = pl.toWorldCoords((cx, cy, 0))
    loc_pl = cq.Plane(origin=o, xDir=pl.xDir, normal=pl.zDir)
    xz = cq.Plane(origin=o, xDir=loc_pl.xDir, normal=-loc_pl.yDir)       # x = radius, y = height
    w = cq.Workplane(xz).polyline(profile).close()
    return w.revolve(360, (0, 0, 0), (0, 1, 0)).val()


def loft(stations, pl=None):
    """Ruled loft through stations [(height, polygon)], all with the same vertex count: a faceted solid.
    Heights are along the plane's normal (z for the default XY plane)."""
    ws = [wire(pts, pl, z) for z, pts in stations]
    return cq.Solid.makeLoft(ws, ruled=True)


# ---------------------------------------------------------------- simple solids
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(p, axis, d, length):
    return cq.Solid.makeCylinder(d / 2, length, V(*p), V(*axis))


def union(*solids):
    solids = [s for s in solids if s is not None]
    out = solids[0]
    if len(solids) > 1:
        out = out.fuse(*solids[1:])
    return out.clean()


def compound(solids):
    return cq.Compound.makeCompound(list(solids))


def mirror_y(s):
    return s.mirror("XZ")


def hex_field(pl, cx, cy, w, h, cell, web, t, clip=None, avoid=()):
    """Hexagonal holes (cell across the flats, `web` between them) filling a w x h rectangle centred on
    (cx, cy) of the plane; cut it through a wall t thick. clip: a 2D polygon the cells must lie inside."""
    r = cell / math.sqrt(3)                       # corner radius of a pointy-top hexagon
    dx, dy = cell + web, 1.5 * r + web * math.sqrt(3) / 2
    cells = []
    ny, nx = int(h / dy) + 2, int(w / dx) + 2
    for j in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            x, y = cx + i * dx + (dx / 2 if j % 2 else 0), cy + j * dy
            if abs(x - cx) + cell / 2 > w / 2 or abs(y - cy) + r > h / 2:
                continue
            if clip is not None and not inside(clip, hexagon(r, x, y, 90)):
                continue
            if any(math.hypot(x - ax, y - ay) < ar + r for ax, ay, ar in avoid):
                continue
            cells.append(cq.Workplane(pl).workplane(offset=-1).polyline(hexagon(r, x, y, 90)).close().extrude(t + 2).val())
    return compound(cells) if cells else None


def inside(poly, pts):
    from shapely.geometry import Polygon
    return Polygon(poly).buffer(1e-6).contains(Polygon(pts))


def slot_field(pl, cx, cy, n, pitch, length, width, t, along_x=True):
    """n round-ended slots, `pitch` apart, cut through a wall t thick on a plane."""
    out = []
    for i in range(n):
        o = (i - (n - 1) / 2) * pitch
        x, y = (cx, cy + o) if along_x else (cx + o, cy)
        out.append(cq.Workplane(pl).workplane(offset=-1).center(x, y).slot2D(length, width, 0 if along_x else 90)
                   .extrude(t + 2).val())
    return compound(out)


# ---------------------------------------------------------------- sleeves, whips, lettering


def text_on(text, em, font, pl, depth, x=0.0, y=0.0):
    """Raised letters (glyphs.solid, the Saira fix) standing `depth` on a plane, centred on (x, y)."""
    from shell import glyphs
    letters, w, h = glyphs.solid(text, em, font, 0.0, depth)
    letters = letters.translate(V(x, y, 0))
    return letters.transformShape(pl.rG), w, h


# ---------------------------------------------------------------- convex bodies from planes
def plane_through(n, p):
    """(unit normal, offset) of the plane through point p with outward normal n: the body is n.x <= d."""
    n = V(*n).normalized()
    return (n.x, n.y, n.z), n.dot(V(*p))


def _outside(n, d, big=600.0):
    n = V(*n)
    ref = V(0, 0, 1) if abs(n.z) < 0.9 else V(1, 0, 0)
    pl = cq.Plane(origin=n * d, xDir=ref.cross(n).normalized(), normal=n)
    return cq.Solid.makeBox(2 * big, 2 * big, big, V(-big, -big, 0)).transformShape(pl.rG)


def hull(planes, extent=300.0):
    """The convex body n.x <= d for every (n, d) in planes: crisp facets at any angle."""
    b = box(-extent, extent, -extent, extent, -extent, extent)
    for n, d in planes:
        b = b.cut(_outside(n, d))
    return b.clean()


def hull_grow(planes, d, keep=()):
    """The same planes moved d outwards (d < 0: inwards); planes whose index is in `keep` stay."""
    return [(n, off if i in keep else off + d) for i, (n, off) in enumerate(planes)]


def hull_shell(planes, wall, open_planes=()):
    """Hollow convex body, `wall` thick; the faces in open_planes (indices) are left open."""
    inner = [(n, off + 5.0 if i in open_planes else off - wall) for i, (n, off) in enumerate(planes)]
    return hull(planes).cut(hull(inner)).clean()


def hull_skin(planes, t, cutter, base=None, keep=()):
    """A layer t thick on the hull's outside, where `cutter` meets it (stripes, armour, inlays); the
    planes in `keep` (indices) do not grow (an open face)."""
    base = base if base is not None else hull(planes)
    return hull(hull_grow(planes, t, keep)).cut(base).intersect(cutter).clean()


# ---------------------------------------------------------------- prisms on the robot's main planes
def xz_prism(pts, y0, y1, ch=0.0):
    """Polygon in (x, z), extruded from y0 to y1 (chamfer ch on the y1 face)."""
    pl = cq.Plane(origin=(0, y0, 0), xDir=(1, 0, 0), normal=(0, 1, 0))      # local y is -z
    return prism([(x, -z) for x, z in pts], pl, y1 - y0, ch_top=ch)


def yz_prism(pts, x0, x1, ch=0.0):
    """Polygon in (y, z), extruded from x0 to x1 (chamfer ch on the x1 face)."""
    pl = cq.Plane(origin=(x0, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))      # local y is z
    return prism(pts, pl, x1 - x0, ch_top=ch)


def xy_prism(pts, z0, z1, ch=0.0):
    pl = cq.Plane(origin=(0, 0, z0), xDir=(1, 0, 0), normal=(0, 0, 1))
    return prism(pts, pl, z1 - z0, ch_top=ch)


def circle_pts(r, cx=0.0, cy=0.0, n=40):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


