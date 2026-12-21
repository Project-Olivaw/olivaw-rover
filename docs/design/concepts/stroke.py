"""Checks the lettering against the print rule: capitals at least 6 mm, strokes at least 0.8 mm.
A glyph whose outline, shrunk by 0.4 mm on every side, loses area into separate pieces or vanishes
has a stroke under 0.8 mm."""
import cadquery as cq
from shapely.geometry import Polygon

from geo import SAIRA, SANS, _ring

for txt, size, font in (("OLIVAW ROVER", 10.0, SAIRA), ("PROJECT OLIVAW", 9.5, SANS), ("P2", 9.5, SANS)):
    flat = cq.Compound.makeText(txt, size, 0.0, fontPath=font, halign="center", valign="center")
    thin = []
    for f in flat.Faces():
        p = Polygon(_ring(f.outerWire()), [_ring(w) for w in f.innerWires()]).buffer(0)
        q = p.buffer(-0.4)
        if q.is_empty or len(getattr(q, "geoms", [q])) > len(getattr(p, "geoms", [p])):
            thin.append(round(p.bounds[0], 1))
    bb = flat.BoundingBox()
    print(f"{txt!r}: {bb.xlen:.1f} mm long, capitals {bb.ylen:.1f} mm, glyphs with a stroke under 0.8 mm: {thin or 'none'}")
