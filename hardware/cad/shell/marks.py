"""The family mark: the two name plates (one per skirt), the model plate (hull, rear) and the two tags. Flat plates
that print face up in black; the letters stand 0.6 mm proud, so the printer pauses when the face is done and the
last three layers come out in orange.

    OLIVAW ROVER                 Saira Expanded ExtraBold, capitals 7.0 mm
    PROJECT OLIVAW | P2          the same face, capitals 6.0 mm, a divider bar between

A plate is built in its own frame: x along the reading direction, y up the letters, z out of the face, the bed at
z = 0. `at` puts it on the robot."""
import pathlib

import cadquery as cq
from OCP.gp import gp_Trsf

from shell import glyphs, kit
from shell.dims import LETTER, M2_HEAD, M2_HOLE, SWAP

FONT = str(pathlib.Path(__file__).resolve().parents[3] / "docs/manual/latex/fonts/SairaExpanded-ExtraBold.ttf")
CAP_PER_EM = 0.696          # Saira Expanded: capital height / font size
PLATE_T = SWAP              # plate under the letters: the pause is at this height
NAME, NAME_CAP = "OLIVAW ROVER", 7.0
MODEL, MODEL_ID, MODEL_CAP = "PROJECT OLIVAW", "P2", 6.0
TAGS = {"tag_r01": ("R-01", 8.0), "tag_p2": ("P2", 10.0)}
PAD, BAR_GAP, SLOT_W = 6.5, 2.6, 1.0
NAME_H, MODEL_H = 12.0, 11.0
SCREW_IN = 4.5              # the two M2 holes, from the plate's ends


def _outline(length, height, c=2.5):
    """A label with two cut corners, leaning forward."""
    hl, hh = length / 2, height / 2
    return kit.prism([(-hl + c, -hh), (hl, -hh), (hl, hh - c), (hl - c, hh), (-hl, hh), (-hl, -hh + c)], cq.Plane.XY(), PLATE_T)


def _screw_holes(body, xs):
    for x in xs:
        body = body.cut(cq.Solid.makeCylinder(M2_HOLE / 2, PLATE_T + 2, cq.Vector(x, 0, -1)))
        body = body.cut(cq.Solid.makeCone(M2_HOLE / 2, M2_HEAD / 2 + 0.3, (M2_HEAD - M2_HOLE) / 2 + 0.3,
                                          cq.Vector(x, 0, PLATE_T - (M2_HEAD - M2_HOLE) / 2), cq.Vector(0, 0, 1)))
    return body


def _text(txt, cap):
    return glyphs.solid(txt, cap / CAP_PER_EM, FONT, PLATE_T - 0.01, PLATE_T + LETTER)


def _screwed(length, height):
    x = length / 2 - SCREW_IN
    return _screw_holes(_outline(length, height), (-x, x)).clean()


def name_plate():
    """(plate body, letters, info)."""
    g, w, _ = _text(NAME, NAME_CAP)
    length = w + 2 * PAD + 10.0
    return _screwed(length, NAME_H), g, dict(length=length, height=NAME_H, text_w=w, cap=NAME_CAP)


def model_plate():
    """The two words, a divider bar, the id."""
    t, tw, _ = _text(MODEL, MODEL_CAP)
    p, pw, _ = _text(MODEL_ID, MODEL_CAP)
    used = tw + 2 * BAR_GAP + SLOT_W + pw
    length, x0 = used + 2 * PAD + 10.0, -used / 2
    xs = x0 + tw + BAR_GAP + SLOT_W / 2
    bar = cq.Solid.makeBox(SLOT_W, MODEL_CAP, LETTER + 0.01, cq.Vector(xs - SLOT_W / 2, -MODEL_CAP / 2, PLATE_T - 0.01))
    letters = cq.Compound.makeCompound([t.moved(cq.Location(cq.Vector(x0 + tw / 2, 0, 0))), bar,
                                        p.moved(cq.Location(cq.Vector(xs + SLOT_W / 2 + BAR_GAP + pw / 2, 0, 0)))])
    return _screwed(length, MODEL_H), letters, dict(length=length, height=MODEL_H, text_w=used, cap=MODEL_CAP)


def tag(name):
    """A glued tag, no screws."""
    text, cap = TAGS[name]
    g, w, h = _text(text, cap)
    return _outline(w + 8.0, h + 6.0), g, dict(length=w + 8.0, height=h + 6.0, text_w=w, cap=cap)


def at(origin, xdir, normal):
    """The location that puts a plate's back on `origin`, reading along xdir, its face towards normal."""
    n = cq.Vector(*normal).normalized()
    x = cq.Vector(*xdir)
    x = (x - n * x.dot(n)).normalized()
    y, o, t = n.cross(x), cq.Vector(*origin), gp_Trsf()
    t.SetValues(x.x, y.x, n.x, o.x, x.y, y.y, n.y, o.y, x.z, y.z, n.z, o.z)
    return cq.Location(t)


def screw_seats(info, loc):
    """[(seat, out)] of a plate's two screws on the robot."""
    out = []
    for sx in (-1, 1):
        x = sx * (info["length"] / 2 - SCREW_IN)
        p = cq.Vertex.makeVertex(x, 0, PLATE_T).moved(loc).Center()
        out.append((p.toTuple(), (cq.Vertex.makeVertex(x, 0, PLATE_T + 1).moved(loc).Center() - p).toTuple()))
    return out


def all_texts():
    return [(NAME, NAME_CAP), (MODEL, MODEL_CAP), (MODEL_ID, MODEL_CAP), *TAGS.values()]
