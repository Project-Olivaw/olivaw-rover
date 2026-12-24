"""Every printed part of the Vector shell: {name: Part}. Handed parts come as _l and _r; a part's solid sits where it
goes on the robot and `flat` lies as it prints. `stage` is the step of the manual's chapter E that fits it."""
from functools import cache

import cadquery as cq
from layout import AXLE_X

from shell import hull, kit, marks, nose, sides, tail, trim, visor, voice
from shell.dims import PLATE_T, SKIN, SKIRT, WALL
from shell.spec import on_bed, pair, part

STAGE = dict(caps=1, splitter=2, glacis=3, tail=4, voice=5, hull=6, visor=7, wings=8, skirts=9, trim=10)
NAME_X = 0.0


def name_at(side):
    """The name plate on a skirt, along the wing's pitch, reading from the front backwards on the left."""
    y = sides.SY0 + SKIRT["thickness_mm"]
    p = sides.pitched_point((NAME_X, y, 95.6))
    q = sides.pitched_point((NAME_X + 1.0, y, 95.6))
    x = (q[0] - p[0], 0.0, q[2] - p[2])
    return marks.at((p[0], side * p[1], p[2]), tuple(-side * c for c in x), (0, side, 0))


def model_at():
    return marks.at((hull.REAR_X, 0.0, 139.6), (0, -1, 0), (-1, 0, 0))


def tag_at(name):
    sy, x = (1, 8.0) if name == "tag_r01" else (-1, 10.0)
    p, n = hull.on_facet(sy, x, 153.0)
    return marks.at(p.toTuple(), (-sy, 0, 0), n.toTuple())


def _swap(made, loc, role, stage, **kw):
    body, letters, _ = made
    whole = body.fuse(letters).clean()
    p = part(whole.moved(loc), "swap", (0, 0, -1), "face up", role, stage, **kw)
    p.flat = on_bed(whole, (0, 0, -1))
    p.show = [("", body.moved(loc), "black"), ("_letters", letters.moved(loc), "orange")]
    return p


def _skirt(side):
    s = sides.skirt()
    s = s if side > 0 else kit.mirror_y(s)
    return part(s, "black", (0, side, 0), "outer face down; flange and ribs up", "skirt, four M2 into the wing", STAGE["skirts"],
                t=WALL, door=True)


def _caps():
    whole, disc, top = trim.hub_cap()
    move = lambda dx: (lambda s: s.translate(cq.Vector(dx, 0, 0)))  # noqa: E731
    out = {}
    for n, f in (("l", lambda s: s), ("r", kit.mirror_y)):
        sy = 1 if n == "l" else -1
        out[f"hub_cap_{n}"] = part(f(whole), "swap", (0, -sy, 0), "back face down", "turbine hub cap, three M2 into the wheel", STAGE["caps"],
                                   t=2.0, copies=[("f", move(0)), ("b", move(-2 * AXLE_X))],
                                   show=[("", f(disc), "black"), ("_top", f(top), "orange")])
    return out


@cache
def built():
    """(parts, extras): extras holds the vent areas and the speaker box's cavity."""
    S = STAGE
    P = _caps()
    P["splitter"] = part(nose.splitter(), "tpu", (0, 0, -1), "bottom down, 3 walls, 10 % gyroid", "nose bumper, two M3 x 12 into nuts",
                         S["splitter"], fill=0.85)
    P["glacis"] = part(nose.glacis(), "white", (0, 0, 1), "top edge down", "nose armour, eye window", S["glacis"], t=WALL)
    P["tail"] = part(tail.tail(), "black", (-1, 0, 0), "back face down", "rear bulkhead: switches, vents, lights", S["tail"], t=PLATE_T)
    P["diffuser"] = part(tail.diffuser(), "black", (1, 0, 0), "web down, fins up", "rear diffuser, two M3 into nuts", S["tail"], t=WALL)
    h, areas = hull.hull()
    P["hull"] = part(h, "white", tuple(hull.ROOF_N), "crown down", "hull over the Jetson and the tower", S["hull"], t=SKIN)
    P["collar"] = part(hull.collar(), "black", tuple(-c for c in hull.ROOF_N), "bottom down", "collar round the lidar, two M3", S["visor"], t=4.0)
    P["visor"] = part(visor.visor(), "black", (0, 0, 1), "top down", "visor over the camera, four M3 into the hull", S["visor"], t=SKIN)
    for n, sy in (("l", 1), ("r", -1)):
        w = sides.wing(sy > 0)
        P[f"wing_{n}"] = part(w if sy > 0 else kit.mirror_y(w), "white", (0, sy, 0), "outer edge down", "side armour: the battery door",
                              S["wings"], t=SKIN, door=True)
        P[f"skirt_{n}"] = _skirt(sy)
    P["mast"] = part(sides.mast(), "tpu", sides.mast_side().toTuple(), "lying on a flat", "whip antenna, pressed into the left wing", S["trim"], door=True)
    P["mast_tip"] = part(sides.mast_tip(), "red", tuple(-sides.mast_axis()), "small end down", "tip of the whip, glued", S["trim"], door=True)
    for n, sy in (("l", 1), ("r", -1)):
        P[f"name_{n}"] = _swap(marks.name_plate(), name_at(sy), "OLIVAW ROVER, two M2 into the skirt", S["trim"], door=True)
    P["model"] = _swap(marks.model_plate(), model_at(), "PROJECT OLIVAW | P2, two M2 into the hull", S["trim"])
    for n in marks.TAGS:
        P[n] = _swap(marks.tag(n), tag_at(n), "tag, glued", S["trim"])
    P.update(_inlays())
    box, cavity, _ = voice.speaker_box()
    P["voice_box"] = part(box, "black", tuple(-sides.pitched_vec(sides.facet_normal(1))), "far wall down", "speaker box under the left wing", S["voice"], t=WALL,
                          option="voice", door=True)
    e = nose.eye()
    P["eye_bezel"] = part(e["bezel"], "black", tuple(-e["normal"]), "back down", "frame of the OLED eye, glued", S["trim"], option="eye")
    P["eye_blank"] = part(e["blank"], "black", tuple(-e["normal"]), "back down", "closes the eye's window when there is no OLED", S["trim"],
                          counted=False)
    return P, dict(vents=areas, cavity=cavity, eye=e)


def _inlays():
    out, s = {}, STAGE["trim"]
    glue = dict(role="inlay, glued", stage=s, how="back down")
    neg = lambda n: tuple(-c for c in n.toTuple())  # noqa: E731
    out.update(pair("glacis_slash", nose.slash(), "orange", neg(nose.normal(1)), **glue))
    hz, n = nose.nose_hazard()
    out.update(pair("nose_bars", hz, "orange", neg(n), **glue))
    strip, n = visor.brow_strip()
    out.update(pair("brow_strip", strip, "orange", neg(n), **glue))
    for i, z in enumerate(visor.LAMPS_Z, 1):
        out.update(pair(f"lamp_{i}", visor.lamp(1, z), "orange", (-1, -visor.SW, 0), **glue))
    for name, x, w in (("hull_slash", 35.0, 8.0), ("hull_slash_thin", 46.5, 3.6)):
        solid, n = trim.hull_slash(x, w)
        out.update(pair(name, solid, "orange", neg(n), **glue))
    wn = sides.facet_normal(2)
    for name, x, w in (("wing_slash", 18.0, 10.0), ("wing_slash_thin", 31.0, 4.0)):
        out.update(pair(name, trim.wing_slash(x, w), "orange", neg(sides.pitched_vec(wn)), door=True, **glue))
    tip, n = trim.wing_tip()
    out.update(pair("wing_tip", tip, "red", neg(sides.pitched_vec(n)), door=True, **glue))
    out.update(pair("tail_light", tail.light(), "red", (1, 0, 0), **glue))
    return out


def parts():
    return built()[0]


def extras():
    return built()[1]


def placed():
    """[(instance, part name, solid)] of every counted piece on the robot."""
    return [(f"shell_{n}{sfx}", n, fn(p.solid)) for n, p in parts().items() if p.counted for sfx, fn in p.copies]


def drawn():
    """[(instance, solid, colour)]: the same, two-colour prints split."""
    out = []
    for n, p in parts().items():
        for sfx, fn in (p.copies if p.counted else []):
            for s2, s, c in (p.show or [("", p.solid, p.colour)]):
                out.append((f"shell_{n}{sfx}{s2}", fn(s), c))
    return out

