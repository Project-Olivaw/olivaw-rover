"""The family mark: the name plates (one per side, on the name blades) and the model plate (on the
rear bulkhead). Flat plates that print face up; the letters stand 0.6 mm proud of the face, so the
printer pauses when the face is done and the last three layers come out in orange.

    OLIVAW ROVER                 Saira Expanded ExtraBold, capitals 7.0 mm
    PROJECT OLIVAW | P2          the same face, capitals 6.0 mm, a divider slot between, as on Lazaro

Each plate is built in its own frame: x along the reading direction, y up the letters, z out of the
face, the bed at z = 0. `place_*` puts it on the robot."""
import pathlib

import cadquery as cq
from OCP.gp import gp_Trsf

from shell import glyphs
from shell.geom import BLADE_Y, BLADE_Z, BULK_X0, LETTER, M2_HEAD, M2_HOLE

FONT = str(pathlib.Path(__file__).resolve().parents[3] / "docs/manual/latex/fonts/SairaExpanded-ExtraBold.ttf")
CAP_PER_EM = 0.696          # Saira Expanded: capital height / font size (measured on Lazaro's plate)
PLATE_T = 2.0               # plate under the letters: the pause is at this height
NAME, NAME_CAP = "OLIVAW ROVER", 7.0
MODEL, MODEL_ID, MODEL_CAP = "PROJECT OLIVAW", "P2", 6.0
PAD, GAP, SLOT_W = 6.5, 2.6, 1.0
CORNER = 2.5                # the two cut corners of a sci-fi label
NAME_H = BLADE_Z[1] - BLADE_Z[0] - 2.0          # 13 mm: 1 mm of blade shows above and below
MODEL_H = 12.0
NAME_ZC = (BLADE_Z[0] + BLADE_Z[1]) / 2
MODEL_ZC = 101.0


def _outline(length, height):
    hl, hh, c = length / 2, height / 2, CORNER
    pts = [(-hl + c, -hh), (hl, -hh), (hl, hh - c), (hl - c, hh), (-hl, hh), (-hl, -hh + c)]
    return cq.Workplane("XY").polyline(pts).close().extrude(PLATE_T).val()


def _screw_holes(body, xs):
    for x in xs:
        hole = cq.Solid.makeCylinder(M2_HOLE / 2, PLATE_T + 2, cq.Vector(x, 0, -1))
        cone = cq.Solid.makeCone(M2_HOLE / 2, M2_HEAD / 2 + 0.3, (M2_HEAD - M2_HOLE) / 2 + 0.3,
                                 cq.Vector(x, 0, PLATE_T - (M2_HEAD - M2_HOLE) / 2), cq.Vector(0, 0, 1))
        body = body.cut(hole).cut(cone)
    return body


def _text(txt, cap):
    return glyphs.solid(txt, cap / CAP_PER_EM, FONT, PLATE_T - 0.01, PLATE_T + LETTER)


def name_plate():
    """(plate body, letters, info): letters centred, an M2 countersunk hole at each end."""
    g, w, h = _text(NAME, NAME_CAP)
    length = w + 2 * PAD + 2 * 5.0
    body = _screw_holes(_outline(length, NAME_H), (-length / 2 + 4.5, length / 2 - 4.5))
    return body.clean(), g, dict(length=length, height=NAME_H, text_w=w, cap=NAME_CAP)


def model_plate():
    """PROJECT OLIVAW | P2: the two words, a divider slot standing as a bar, the id."""
    t, tw, _ = _text(MODEL, MODEL_CAP)
    p, pw, _ = _text(MODEL_ID, MODEL_CAP)
    used = tw + 2 * GAP + SLOT_W + pw
    length = used + 2 * PAD + 2 * 5.0
    x0 = -used / 2
    t = t.moved(cq.Location(cq.Vector(x0 + tw / 2, 0, 0)))
    xs = x0 + tw + GAP + SLOT_W / 2
    bar = cq.Solid.makeBox(SLOT_W, MODEL_CAP, LETTER + 0.01, cq.Vector(xs - SLOT_W / 2, -MODEL_CAP / 2, PLATE_T - 0.01))
    p = p.moved(cq.Location(cq.Vector(xs + SLOT_W / 2 + GAP + pw / 2, 0, 0)))
    letters = cq.Compound.makeCompound([t, bar, p])
    body = _screw_holes(_outline(length, MODEL_H), (-length / 2 + 4.5, length / 2 - 4.5))
    return body.clean(), letters, dict(length=length, height=MODEL_H, text_w=used, cap=MODEL_CAP)


def _trsf(ex, ey, ez, origin):
    t = gp_Trsf()
    t.SetValues(ex[0], ey[0], ez[0], origin[0], ex[1], ey[1], ez[1], origin[1], ex[2], ey[2], ez[2], origin[2])
    return cq.Location(t)


def name_location(side):
    """Left (side = 1): on the blade's outer face, reading towards -x as seen from the left."""
    y = side * BLADE_Y[1]
    return _trsf((-side, 0, 0), (0, 0, 1), (0, side, 0), (0.0, y, NAME_ZC))


def model_location():
    """On the bulkhead's back face, reading towards -y as seen from behind."""
    return _trsf((0, -1, 0), (0, 0, 1), (-1, 0, 0), (BULK_X0, 0.0, MODEL_ZC))


def fused(body, letters):
    return body.fuse(letters).clean()
