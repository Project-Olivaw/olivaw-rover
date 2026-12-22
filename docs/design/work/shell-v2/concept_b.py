"""Concept B, VECTOR: a low cyberpunk wedge. A trapezoid hull with 55 degree side facets and a raked tail
over the Jetson, a black collar round the lidar, a black chevron visor over the camera with slit lamps, a
sharp white glacis on a black TPU splitter, low wide wings over the wheels (the battery doors) on black
skirts with octagonal arches, turbine hub caps, a black bulkhead with red light strips, orange slashes.
"""
import b_parts as bp
import b_trim as bt
import base
import kit
from shell import marks

TITLE = "B  VECTOR"
LINE = ("Low cyberpunk wedge: a faceted hull with a raked tail, a black chevron visor, a sharp glacis, "
        "flared wings on black skirts with octagonal arches, turbine hubs.")
NAME_AT = (0.0, bp.SKIRT_Y0 + bp.SKIRT_T, 97.0)
MODEL_AT = (bp.REAR_X, 0.0, 140.0)
VISOR_SCREWS = ((bp.VISOR_X0 + bp.SKIN, 33.5, 178.0), (bp.VISOR_X0 + bp.SKIN, -33.5, 178.0))
GLACIS_TABS = ((110.0, 44.0), (110.0, -44.0))
REAR_WALL = ((30.0, 130.0), (-30.0, 130.0))


def _plates():
    out = {}
    for which, at_, xdir, n in (("name", NAME_AT, (-1, 0, 0), (0, 1, 0)), ("model", MODEL_AT, (0, -1, 0), (-1, 0, 0))):
        body, letters, info, loc = base.plate_at(which, at_, xdir, n)
        b0, l0, _ = marks.name_plate() if which == "name" else marks.model_plate()
        out[f"{which}_plate"] = base.spec(body.fuse(letters).clean(), "white", how="face up; pause at 2.0 mm, orange letters",
                                          flat=b0.fuse(l0).clean(), t=2.0, mirror=(which == "name"), door=(which == "name"),
                                          spool="white PLA+, orange from 2.0 mm",
                                          show=[("", body, "white"), ("_letters", letters, "orange")])
        out[f"{which}_plate"]["info"], out[f"{which}_plate"]["loc"] = info, loc
    return out


def tag(text, cap, sy, x, z):
    """A black tag plate (1.6 mm, cut corners) with raised orange letters (0.6 mm, a pause), glued on a
    side facet of the hull. Returns (plate, letters, flat solid)."""
    pl, n = bp.facet_plane(sy, x, z)
    n = -pl.zDir
    o = pl.origin
    face = kit.plane(o.toTuple(), n.toTuple(), (-sy, 0, 0))
    top = kit.plane((o + n * 1.6).toTuple(), n.toTuple(), (-sy, 0, 0))
    letters, w, h = base.stencil(text, cap, top, 0.6)
    hw, hh, c = w / 2 + 4.0, h / 2 + 3.0, 2.5
    plate = kit.prism([(-hw + c, -hh), (hw, -hh), (hw, hh - c), (hw - c, hh), (-hw, hh), (-hw, -hh + c)], face, 1.6)
    base.note_text(text, cap)
    whole = plate.fuse(letters).clean()
    return plate, letters, base.on_bed(whole, (-n).toTuple())


def facet_slash(x, w):
    """A 1 mm orange slash on the left side facet of the hull, leaning forward, centred at x."""
    pl, n = bp.facet_plane(1, x, 156.0)
    face = kit.plane(pl.origin.toTuple(), n.toTuple(), (1, 0, 0))     # local y runs down the facet
    return kit.prism([(-12.0, 8.0), (-12.0 + w, 8.0), (12.0, -8.0), (12.0 - w, -8.0)], face, 1.0)


def _hull():
    h, areas = bp.hull()
    for y, z in REAR_WALL:                                   # the rear wall's two M3 into the bulkhead's bosses
        h = h.cut(kit.cyl((bp.REAR_X - 1, y, z), (1, 0, 0), 3.4, 4.0))
    return h.clean(), areas


def _collar():
    c = bp.collar()
    for x, y, z in VISOR_SCREWS:
        c = c.cut(kit.cyl((x - 8.0, y, z), (1, 0, 0), 1.6, 9.0))
    return c.clean()


def _visor():
    v = bp.visor()
    for x, y, z in VISOR_SCREWS:
        v = v.cut(kit.cyl((x - 2.0, y, z), (1, 0, 0), 2.4, 4.0))           # the screw's clearance in the rear wall
        v = v.cut(kit.cyl((100.0, y, z), (1, 0, 0), 4.2, 30.0))           # the driver's access hole in the front
    return v.clean()


def _glacis():
    g = bt.glacis()
    inside = kit.hull(bt.glacis_planes())
    for x, y in GLACIS_TABS:
        tab = kit.box(x - 6.0, x + 6.0, min(y - 6.0, 1.7 * y), max(y + 6.0, 1.7 * y), 52.4, 55.0).intersect(inside)
        g = g.fuse(tab.cut(kit.cyl((x, y, 50.0), (0, 0, 1), 3.4, 8.0)))
    return g.clean()


def parts():
    hull, areas = _hull()
    collar = _collar()
    visor = _visor()
    glacis = _glacis()
    wing = bp.wing()
    skirt = bp.skirt()
    tail = bp.tail()
    cap, disc, top = bt.hub_cap()
    st, _, _ = base.stencil("R-01", 9.0, kit.plane((-60.0, bp.SKIRT_Y0 + bp.SKIRT_T + 0.01, 80.0), (0, -1, 0), (-1, 0, 0)), 0.6)
    base.note_text("R-01", 9.0)
    P = {
        "hull": base.spec(hull, "white", how="crown down", flat=base.on_bed(hull, (0, 0, 1)), t=bp.SKIN),
        "collar": base.spec(collar, "black", "PETG", how="bottom down", flat=base.on_bed(collar, (0, 0, -1)), t=3.0),
        "visor": base.spec(visor, "black", "PETG", how="top down", flat=base.on_bed(visor, (0, 0, 1)), t=bp.SKIN),
        "lamp_hi": base.spec(bp.lamp(1, 163.0), "lamp", how="flat", flat=base.on_bed(bp.lamp(1, 163.0), (-1, 0, 0)), fill=1.0,
                             mirror=True, spool="yellow matte PLA"),
        "lamp_lo": base.spec(bp.lamp(1, 157.0), "lamp", how="flat", flat=base.on_bed(bp.lamp(1, 157.0), (-1, 0, 0)), fill=1.0,
                             mirror=True, spool="yellow matte PLA"),
        "glacis": base.spec(glacis, "white", how="bottom down", flat=base.on_bed(glacis, (0, 0, -1)), t=bt.GLACIS_T),
        "splitter": base.spec(bt.splitter(), "tpu", "TPU", how="bottom down, 3 walls, 10 % gyroid",
                              flat=base.on_bed(bt.splitter(), (0, 0, -1)), fill=0.5),
        "wing": base.spec(wing, "white", how="outer wall down", flat=base.on_bed(wing, (0, 1, 0)), t=bp.SKIN, mirror=True, door=True),
        "skirt": base.spec(skirt.cut(st), "black", "PETG", how="flat, outer face up", flat=base.on_bed(skirt.cut(st), (0, -1, 0)),
                           t=bp.SKIRT_T, mirror=True, door=True),
        "tail": base.spec(tail, "black", "PETG", how="back face down", flat=base.on_bed(tail, (-1, 0, 0)), t=2.4),
        "hub_cap": base.spec(cap, "black", how="back face down; pause at 1.6 mm, orange", flat=base.on_bed(cap, (0, -1, 0)), t=2.0,
                             copies=base.wheel_copies(), spool="black PLA+, orange from 1.6 mm",
                             show=[("", disc, "black"), ("_top", top, "orange")]),
        "mast": base.spec(bt.mast(), "tpu", "TPU", how="lying on a flat", flat=base.on_bed(bt.mast(), (0, 1, 0)), fill=1.0),
        "mast_tip": base.spec(bt.mast_tip(), "red", "PETG", how="small end down", flat=base.on_bed(bt.mast_tip(), (0, 0, -1)), fill=1.0),
        "glacis_slash": base.spec(bt.glacis_slash(), "orange", how="back down", flat=base.on_bed(bt.glacis_slash(), (-bt.facet_normal(1)).toTuple()),
                                  fill=1.0, mirror=True),
        "wing_slash": base.spec(bt.wing_slash(0), "orange", how="back down", flat=base.on_bed(bt.wing_slash(0), (-bp.wing_normal()).toTuple()),
                                fill=1.0, mirror=True),
        "wing_slash_thin": base.spec(bt.wing_slash(1), "orange", how="back down",
                                     flat=base.on_bed(bt.wing_slash(1), (-bp.wing_normal()).toTuple()), fill=1.0, mirror=True),
        "wing_tip": base.spec(bt.wing_tip(), "red", "PETG", how="back down", flat=base.on_bed(bt.wing_tip(), (-1, 0, -0.55)), fill=1.0,
                              mirror=True),
        "visor_strip": base.spec(bt.visor_strip(), "ice", how="back down", flat=base.on_bed(bt.visor_strip(), (-1, -0.16, -0.9)), fill=1.0,
                                 mirror=True),
        "tail_light": base.spec(bp.tail_light(1), "redlamp", "PETG", how="flat", flat=base.on_bed(bp.tail_light(1), (0, 0, -1)), fill=1.0,
                                mirror=True, spool="red PETG"),
        "tail_hazard": base.spec(bp.tail_hazard(), "yellow", how="flat", flat=base.on_bed(bp.tail_hazard(), (1, 0, 0)), fill=1.0),
        "nose_hazard": base.spec(bt.splitter_hazard(1), "yellow", how="flat",
                                 flat=base.on_bed(bt.splitter_hazard(1), (-0.947, -0.321, 0)), fill=1.0, mirror=True),
    }
    for name, x, w in (("facet_slash", 46.0, 8.0), ("facet_slash_thin", 58.0, 4.0)):
        sl = facet_slash(x, w)
        P[name] = base.spec(sl, "orange", how="back down", flat=base.on_bed(sl, (0, -0.816, -0.578)), fill=1.0, mirror=True)
    P.update(_plates())
    for name, text, cap_, sy, x, z in (("tag_r01", "R-01", 8.0, 1, 10.0, 156.0), ("tag_p2", "P2", 10.0, -1, 16.0, 156.0)):
        plate, letters, flat = tag(text, cap_, sy, x, z)
        P[name] = base.spec(plate.fuse(letters).clean(), "black", how="face up; pause at 1.6 mm, orange letters", flat=flat,
                            fill=1.0, spool="black PLA+, orange from 1.6 mm", show=[("", plate, "black"), ("_letters", letters, "orange")])
    box, cav, spk = base.speaker_box(bt.voice_plane(), bt.SPK["w"], bt.SPK["h"], bt.SPK["d"], port_on_box=False)
    P["voice_box"] = base.spec(box, "black", "PETG", how="far wall down", flat=base.on_bed(box, (-bp.wing_normal()).toTuple()), t=1.6,
                               option="voice", door=True)
    global _EX
    _EX = dict(areas=areas, cavity=cav, speaker=spk)
    return P


def hardware():
    hw = []
    for sy in (1, -1):
        s = "l" if sy > 0 else "r"
        hw += [base.screw(f"tail_block_{s}", "m3", 8, (bp.TAIL_X0, sy * 16.0, 114.0), (-1, 0, 0)),
               base.screw(f"wing_front_{s}", "m3", 20, (92.0, sy * 34.0, 122.6), (0, 0, 1)),
               base.screw(f"wing_rear_{s}", "m3", 10, (bp.TAIL_X0, sy * 68.0, 117.0), (-1, 0, 0)),
               base.screw(f"foot_{s}", "m3", 8, (45.0, sy * 35.0, 127.6), (0, 0, 1)),
               base.screw(f"rear_wall_{s}", "m3", 8, (bp.REAR_X, sy * 30.0, 130.0), (-1, 0, 0)),
               base.screw(f"splitter_{s}", "m3", 16, (93.0, sy * 47.0, 43.0), (0, 0, -1), visible=False),
               base.screw(f"glacis_{s}", "m3", 25, (110.0, sy * 44.0, 36.0), (0, 0, -1), visible=False),
               base.screw(f"visor_{s}", "m2", 8, VISOR_SCREWS[0 if sy > 0 else 1], (1, 0, 0), visible=False)]
        hw += [("ins_" + n, None, 0.35) for n in (f"wing_rear_{s}", f"foot_{s}", f"rear_wall_{s}")]
        hw += [("nut_splitter_" + s, None, 0.24), ("nut_glacis_" + s, None, 0.24)]
        hw += base.screws_on(f"skirt_{s}", "m2", 6, [(x, sy * (bp.SKIRT_Y0 + bp.SKIRT_T), 104.0) for x in bp.SKIRT_SCREWS], (0, sy, 0))
    hw += [base.screw(f"collar_{i}", "m2", 10, (x, y, bp.COLLAR_TOP - 1.4), (0, 0, 1)) for i, (x, y) in enumerate(bp.collar_screws(), 1)]
    hw += [(f"nut_collar_{i}", None, 0.1) for i in range(1, 5)]
    P_ = _plates()
    for which in ("name", "model"):
        sp = P_[f"{which}_plate"]
        screws = base.plate_screws(f"{which}_plate", sp["info"], sp["loc"])
        hw += screws
        if which == "name":
            hw += [(n + "_r", kit.mirror_y(h), g) for n, h, g in screws]
    caps = base.cap_screws("cap", 2.0)
    for suffix, fn in base.wheel_copies():
        hw += [(n + suffix, fn(h), g) for n, h, g in caps]
    return hw


def extras():
    e = _EX
    module, _, eye, glass = base.oled(bt.eye_plane())
    refs = {"oled": module, "speaker": e["speaker"], "buzzer": base.buzzer_ref((bp.TAIL_X1, bp.BUZZER[0], bp.BUZZER[1]), (1, 0, 0)),
            "pam8403": base.pam_ref()}
    a = e["areas"]
    return dict(
        vents=dict(intake=[("roof hex lattice", a["intake"])], exhaust=[("facet panel, connector notch, rake slots", a["exhaust"])]),
        voice=dict(cavity=e["cavity"], port=base.PORT_D),
        refs=refs,
        allowed=[("speaker", "voice_box"), ("mast", "wing"), ("mast_tip", "mast")],
        scene=[("eye", eye, "screen"), ("eye_glass", glass, "glass")],
        notes=[f"roof cells {a['intake']:.0f} mm2", f"speaker box {e['cavity']:.1f} cm3"],
    )
