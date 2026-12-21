"""Shapes the three shell concepts are made of: flat plates (every shell part prints flat), prisms,
wheels and hub caps, the name and the model plate. Massing only: no screws, ribs or fillets yet.

A concept part is a `Piece`: its name starts with a colour prefix the renderer understands
(see COLOR_PREFIX), and it carries its spool and print orientation for the part list."""
import math
from dataclasses import dataclass

import cadquery as cq

from base import SAIRA, SANS

# name prefix -> brand colour name (kit_colors resolves it); first match wins
COLOR_PREFIX = [("wh_", "print_white"), ("or_", "print_orange"), ("rd_", "print_red"), ("bk_", "print_black"),
                ("tp_", "tpu_black"), ("ye_", "print_yellow"), ("ib_", "print_iceblue")]
DENSITY = {"PLA+": 1.24, "PETG": 1.27, "TPU": 1.21}
SPOOL = {("wh_", "PLA+"): "white PLA+", ("wh_", "PETG"): "white Rapid PETG", ("or_", "PLA+"): "orange PLA+",
         ("rd_", "PETG"): "red PETG", ("bk_", "PETG"): "black PETG", ("bk_", "PLA+"): "black PLA+",
         ("tp_", "TPU"): "black TPU 95A", ("ye_", "PLA+"): "yellow matte PLA", ("ib_", "PLA+"): "ice blue matte PLA"}


@dataclass
class Piece:
    name: str                  # e.g. "wh_carapace_l"; the prefix decides colour and spool
    shape: cq.Shape            # in the robot frame
    material: str              # PLA+, PETG or TPU
    orient: str                # how it lies on the bed
    role: str                  # one line: what it is for
    fill: float = 0.9          # share of solid: thin plates are nearly all perimeter and skin
    count_as: str = ""         # parts that are the same print (mirror pairs) share this key

    @property
    def mass_g(self):
        return self.shape.Volume() / 1000 * DENSITY[self.material] * self.fill

    @property
    def spool(self):
        return next(v for (k, m), v in SPOOL.items() if self.name.startswith(k) and m == self.material)


def _v(p):
    return cq.Vector(*p)


def plate(pts, t=2.0, inward=None):
    """A flat plate whose outer face is the polygon `pts` (3D, coplanar, in order). It is `t` thick,
    grown towards `inward` (a point on the inner side; default: the robot's centre above the deck)."""
    w = cq.Wire.makePolygon([_v(p) for p in pts], close=True)
    f = cq.Face.makeFromWires(w)
    n = f.normalAt()
    c = f.Center()
    target = _v(inward or (0, 0, 120))
    if (target - c).dot(n) < 0:
        n = -n
    return cq.Solid.extrudeLinear(f, n * t)


def prism_xz(pts, y0, y1):
    """A side profile (x, z) extruded across y from y0 to y1."""
    w = cq.Wire.makePolygon([cq.Vector(x, y0, z) for x, z in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, y1 - y0, 0))


def prism_xy(pts, z0, z1):
    """A plan (x, y) extruded up from z0 to z1."""
    w = cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, z1 - z0))


def prism_yz(pts, x0, x1):
    """A front profile (y, z) extruded along x from x0 to x1."""
    w = cq.Wire.makePolygon([cq.Vector(x0, y, z) for y, z in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(x1 - x0, 0, 0))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cyl_y(d, y0, y1, x, z):
    return cq.Solid.makeCylinder(d / 2, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def cyl_z(d, z0, z1, x, y):
    return cq.Solid.makeCylinder(d / 2, z1 - z0, cq.Vector(x, y, z0), cq.Vector(0, 0, 1))


def fuse(shapes):
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.clean()


def cut(shape, cutters):
    for c in cutters:
        shape = shape.cut(c)
    return shape


def mirror(shape):
    """The right-hand twin of a left-hand part (mirrored across the x-z plane)."""
    return shape.mirror("XZ")


def _ring(wire, n=160):
    return [(v.x, v.y) for v in (wire.positionAt(i / n) for i in range(n))]


def text_solid(txt, size, origin, xdir, normal, font=SAIRA, depth=0.6):
    """Letters `depth` deep behind the face at `origin` (normal points out of the face), centred.
    Cut it from the panel to deboss; `size` is the font size (capitals are about 0.7 of it).
    Saira's R has a self-crossing outline that OCCT cannot extrude: every glyph outline is
    resampled and cleaned (shapely buffer(0)) before it is extruded."""
    from shapely.geometry import Polygon
    flat = cq.Compound.makeText(txt, size, 0.0, fontPath=font, halign="center", valign="center")
    solids = []
    for f in flat.Faces():
        poly = Polygon(_ring(f.outerWire()), [_ring(w) for w in f.innerWires()]).buffer(0)
        for g in getattr(poly, "geoms", [poly]):
            outer = cq.Wire.makePolygon([cq.Vector(x, y, 0) for x, y in g.exterior.coords[:-1]], close=True)
            inner = [cq.Wire.makePolygon([cq.Vector(x, y, 0) for x, y in r.coords[:-1]], close=True) for r in g.interiors]
            solids.append(cq.Solid.extrudeLinear(cq.Face.makeFromWires(outer, inner), cq.Vector(0, 0, depth + 0.05)))
    pl = cq.Plane(origin=origin, xDir=xdir, normal=normal)
    shape = cq.Compound.makeCompound(solids).moved(cq.Location(pl))
    return shape.moved(cq.Location(cq.Vector(*normal) * -depth))


def text_extent(txt, size, font=SAIRA):
    """Width and capital height of a line of text, in mm."""
    bb = cq.Compound.makeText(txt, size, 0.0, fontPath=font, halign="center", valign="center").BoundingBox()
    return bb.xlen, bb.ylen


def deboss(panel, lines, origin, xdir, normal, size, font=SAIRA, gap=1.5):
    """Cut one or more centred lines of text 0.6 mm into a face of `panel`."""
    o = cq.Vector(*origin)
    up = cq.Vector(*normal).cross(cq.Vector(*xdir))
    out = panel
    n = len(lines)
    for i, ln in enumerate(lines):
        dz = ((n - 1) / 2 - i) * (size + gap)
        out = out.cut(text_solid(ln, size, (o + up * dz).toTuple(), xdir, normal, font))
    return out


def side_text(panel, lines, x, y_face, z, size, side=1, font=SAIRA):
    """Text on a vertical face whose outward normal is +y (side=1, left) or -y (side=-1, right)."""
    return deboss(panel, lines, (x, y_face, z), (-side, 0, 0), (0, side, 0), size, font)


def rear_text(panel, lines, x_face, y, z, size, font=SANS):
    """Text on a vertical face looking backwards (-x)."""
    return deboss(panel, lines, (x_face, y, z), (0, -1, 0), (-1, 0, 0), size, font)


def tyre(d, w, x, yc, z, t=6.0, lugs=20, lug_depth=2.5):
    """A TPU tyre with lugs across the tread (yc: tyre centre in y)."""
    ring = cyl_y(d, yc - w / 2, yc + w / 2, x, z).cut(cyl_y(d - 2 * t, yc - w / 2 - 1, yc + w / 2 + 1, x, z))
    cuts = []
    for i in range(lugs):
        a = 2 * math.pi * i / lugs
        g = box(-2.0, 2.0, yc - w / 2 - 1, yc + w / 2 + 1, d / 2 - lug_depth, d / 2 + 1)
        g = g.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), math.degrees(a)).moved(cq.Location(cq.Vector(x, 0, z)))
        cuts.append(g)
    return cut(ring, cuts)


def rim(d_out, w, x, yc, z, side=1, web=3.0, hub=20.0):
    """A cup-shaped printed rim: an outer band and a web on the motor side, with the hub's hole
    (the hub itself, its D bore and clamp screw, stay as today's wheel)."""
    s = side
    y_in = yc - s * w / 2                                   # the motor side
    band = cyl_y(d_out, yc - w / 2, yc + w / 2, x, z)
    y0, y1 = (y_in + web, yc + w / 2 + 1) if s > 0 else (yc - w / 2 - 1, y_in - web)
    band = band.cut(cyl_y(d_out - 8, y0, y1, x, z))
    return band.cut(cyl_y(hub, yc - w / 2 - 1, yc + w / 2 + 1, x, z))


def hub_cap(d, x, y_face, z, side=1, h=6.0, boss=22.0):
    """A clip-on hub cap on the outer face of the rim: a chamfered disc, a recessed ring and a
    hexagonal centre boss. It clips to the rim's lip, never to the motor shaft."""
    s = side
    y0, y1 = (y_face, y_face + h) if s > 0 else (y_face - h, y_face)
    disc = cq.Solid.makeCone(d / 2, d / 2 - h * 0.7, h, cq.Vector(x, y_face, z), cq.Vector(0, s, 0))
    groove = cyl_y(d * 0.72, y0, y1, x, z).cut(cyl_y(d * 0.72 - 4, y0 - 1, y1 + 1, x, z))
    groove = groove.moved(cq.Location(cq.Vector(0, s * (h - 1.2), 0)))
    hexa = cq.Workplane(cq.Plane(origin=(x, y1 if s > 0 else y0, z), xDir=(1, 0, 0), normal=(0, s, 0))).polygon(6, boss).extrude(3.0).val()
    return disc.cut(groove).fuse(hexa).clean()


def mast(x, y, z0, z1, d=8.0, tip=None):
    """A round mast; `tip` (diameter) adds a ball at the top."""
    m = cyl_z(d, z0, z1, x, y)
    if tip:
        m = m.fuse(cq.Solid.makeSphere(tip / 2, cq.Vector(x, y, z1)))
    return m
