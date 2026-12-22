"""The livery and the texture, so the shell reads as armour and not as boxes:

- an orange stripe on each glacis half: together a chevron pointing up the nose (orange PLA+ strips,
  1 mm, glued on; they print flat);
- "R-01" debossed 0.6 mm into each battery hatch's outer face, stencil-style, and a honeycomb of
  hex windows over the rear half of each hatch (the pack shows through);
- a honeycomb grille in the bulkhead over the rear motor driver, in place of plain slots;
- yellow hazard chevrons beside the power switches: pockets 0.8 mm deep in the bulkhead's back
  face, filled by yellow matte PLA inlays (pressed in, a drop of glue).

Every pocket on a face that prints down stays under the 60 mm2 a bridge may span (shell/checks.py)."""
import math

import cadquery as cq

from shell import glyphs
from shell.front import GA, GB, GD, _facet_normal
from shell.geom import BULK_X0, mirror, poly
from shell.marks import CAP_PER_EM, FONT

STRIPE = dict(s=(0.03, 0.80), t=(0.84, 0.43), w=0.13, thick=1.0)   # along the facet: s outwards, t upwards
STENCIL, STENCIL_CAP, STENCIL_DEPTH = "R-01", 8.5, 0.6
HEX_AF, HEX_WEB = 4.2, 1.5                                          # hatch windows: across flats, web
GRILLE = dict(y=38.0, z=(60.5, 87.0), af=5.0, web=1.6)              # bulkhead honeycomb: half width, z range
CHEVRON = dict(y=78.0, z=(93.5, 100.5), w=10.0, h=5.5, arm=2.2, depth=0.8, fit=0.15)


def _v(p):
    return cq.Vector(*p)


def _facet_point(s, t, out=0.0):
    a, d, b = _v(GA), _v(GD), _v(GB)
    return a + (d - a) * s + (b - a) * t + _facet_normal() * out


def stripe(side):
    """The orange strip on the left (side = 1) or right glacis half."""
    s0, s1 = STRIPE["s"]
    t0, t1 = STRIPE["t"]
    h = STRIPE["w"] / 2
    pts = [_facet_point(s0, t0 - h), _facet_point(s1, t1 - h), _facet_point(s1, t1 + h), _facet_point(s0, t0 + h)]
    face = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
    body = cq.Solid.extrudeLinear(face, _facet_normal() * STRIPE["thick"])
    return body if side > 0 else mirror(body)


def stripe_bed(side):
    """The strip prints on its outer face: (origin, normal away from the bed, x direction)."""
    n = _facet_normal()
    o = _facet_point(0.0, 0.0, STRIPE["thick"])
    x = (_v(GD) - _v(GA)).normalized()
    if side < 0:
        o, n, x = (cq.Vector(v.x, -v.y, v.z) for v in (o, n, x))
    return o, -n, x


def _hexagon(plane, u, v, af, depth, offset):
    r = af / math.sqrt(3)
    pts = [(u + r * math.cos(math.radians(60 * k)), v + r * math.sin(math.radians(60 * k))) for k in range(6)]
    return poly(plane, pts, depth, offset)


def honeycomb(plane, u0, u1, v0, v1, af, web, depth, offset=1.0):
    """Hex prisms (flats along u) filling the rectangle u0..u1, v0..v1 of `plane`, each whole."""
    r = af / math.sqrt(3)
    du, dv = 1.5 * r + web * math.sqrt(3) / 2, (af + web) / 2
    out, j, v = [], 0, v0 + af / 2
    while v <= v1 - af / 2 + 1e-6:
        u = u0 + r + (du if j % 2 else 0.0)
        while u <= u1 - r + 1e-6:
            out.append(_hexagon(plane, u, v, af, depth, offset))
            u += 2 * du
        v += dv
        j += 1
    return out


def stencil(o, normal, side):
    """'R-01' debossed at the point o of a face whose outward normal is `normal`, reading from
    outside. On the left the text runs towards -x (the robot's front on the reader's left), on the right towards +x."""
    g, _, _ = glyphs.solid(STENCIL, STENCIL_CAP / CAP_PER_EM, FONT, -STENCIL_DEPTH, 1.0)
    at = cq.Plane(origin=o, xDir=(-side, 0, 0), normal=normal)
    return g.moved(cq.Location(at))


def bulkhead_cuts():
    """The honeycomb over the rear driver and the four chevron pockets, from the back face."""
    pl = cq.Plane(origin=(BULK_X0, 0, 0), xDir=(0, -1, 0), normal=(-1, 0, 0))    # u = -y, v = z, normal backwards
    y, (z0, z1) = GRILLE["y"], GRILLE["z"]
    cuts = honeycomb(pl, -y, y, z0, z1, GRILLE["af"], GRILLE["web"], depth=6.0)
    for s in (1, -1):
        for z in CHEVRON["z"]:
            cuts.append(chevron(s * CHEVRON["y"], z, 0.0).translate((BULK_X0 - 0.01, 0, 0)))
    return cuts


def chevron(y, z, fit):
    """An upward chevron in the y-z plane, from x = 0 to x = depth (into the bulkhead); `fit` shrinks it."""
    c = CHEVRON
    hw, h, a = c["w"] / 2 - fit, c["h"] - 2 * fit, c["arm"] - 2 * fit
    pts = [(-hw, 0.0), (0.0, h - a), (hw, 0.0), (hw, a), (0.0, h), (-hw, a)]
    w = cq.Wire.makePolygon([cq.Vector(0.0, y + py, z + pz - c["h"] / 2) for py, pz in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(c["depth"] + 0.01, 0, 0))


def chevron_inlay():
    """The inlay, drawn at the left upper pocket, flush with the back face."""
    c = CHEVRON
    return chevron(c["y"], c["z"][1], c["fit"]).translate((BULK_X0, 0, 0))


def chevron_places():
    c = CHEVRON
    return [(f"shell_hazard_{n}{k}", cq.Location(cq.Vector(0, y - c["y"], z - c["z"][1])))
            for n, y in (("l", c["y"]), ("r", -c["y"])) for k, z in enumerate(c["z"], 1)]
