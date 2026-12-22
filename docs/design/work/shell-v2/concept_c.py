"""Concept C, CANOPY: an open-air field rover. Low flanks with orange greenhouse ribs, the Jetson open to
the air under a small tilted solar canopy on black hexagonal struts, a sun visor with an orange collar
round the lidar, cargo panniers with a hex lattice over the wheels (the battery doors), a fascia with
the OLED eye in a sunrise of slots, a black tail frame, petal hub caps, a leaf-tipped TPU whip.
"""
import cadquery as cq

import base
import c_parts as cp
import c_trim as ct
import kit
from shell import marks

TITLE = "C  CANOPY"
LINE = ("Open-air field rover: ribbed low flanks, a tilted solar canopy over the open Jetson on hexagonal struts, "
        "a sun visor and collar round the lidar, hex-lattice cargo panniers, a sunrise eye, petal hubs.")
NAME_X, NAME_SLANT = -12.0, 14.5             # name plate centre on the pannier: x, mm up the outer face
MODEL_AT = (cp.TAIL_X0, 0.0, 101.5)
SPK = dict(x=-57.0, z=136.5, w=50.0, h=23.0, d=21.0)
TAGS = (("tag_r01", "R-01", 1), ("tag_p2", "P2", -1))


def _voice_plane():
    return kit.plane((SPK["x"], cp.FLANK_Y0 - 0.5, SPK["z"]), (0, -1, 0), (1, 0, 0))


def _name_where(sy):
    """(origin, xdir, normal) of the name plate's back face on the left (sy 1) or right (sy -1) pannier."""
    pl = cp.wall_plane(NAME_X, cp.BASKET["z0"], 0.0)
    o = pl.toWorldCoords((0, NAME_SLANT, 0))
    n = pl.zDir
    return (o.x, sy * o.y, o.z), (-sy, 0, 0), (n.x, sy * n.y, n.z)


def _plate(which, where, xdir, n, door):
    body, letters, info, loc = base.plate_at(which, where, xdir, n)
    b0, l0, _ = marks.name_plate() if which == "name" else marks.model_plate()
    sp = base.spec(body.fuse(letters).clean(), "white", how="face up; pause at 2.0 mm, orange letters", flat=b0.fuse(l0).clean(),
                   t=2.0, door=door, spool="white PLA+, orange from 2.0 mm", show=[("", body, "white"), ("_letters", letters, "orange")])
    sp["info"], sp["loc"] = info, loc
    return sp


def _plates():
    out = {f"name_plate_{s}": _plate("name", *_name_where(sy), True) for s, sy in (("l", 1), ("r", -1))}
    out["model_plate"] = _plate("model", MODEL_AT, (0, -1, 0), (-1, 0, 0), False)
    return out


def _pannier(plates):
    """The left pannier with bosses behind its name plate's two M2 screws."""
    s = cp.basket()
    sp = plates["name_plate_l"]
    n = kit.V(*cp._out_n())
    xs = sp["info"]["length"] / 2 - 4.5
    for sx in (-xs, xs):
        seat = cq.Vertex.makeVertex(sx, 0, marks.PLATE_T).moved(sp["loc"]).Center()
        o = seat - n * (marks.PLATE_T + 0.4)
        boss = kit.cyl(o.toTuple(), (-n).toTuple(), 6.0, 4.0)
        s = s.fuse(boss.intersect(kit.hull(cp.basket_planes()))).cut(kit.cyl((o + n * 1.0).toTuple(), (-n).toTuple(), 1.6, 7.0))
    return s.clean()


def _flat(s, down):
    return base.on_bed(s, down)


def parts():
    plates = _plates()
    pannier = _pannier(plates)
    flank = cp.flank()
    canopy, panel, grid = cp.canopy(), cp.solar_panel(), cp.solar_grid()
    visor, cap, fascia, tail = cp.visor(), ct.hub_cap(), ct.fascia(), ct.tail()
    s_rear, s_front, s_vis = cp.canopy_strut(cp.CANOPY_STRUTS[0]), cp.canopy_strut(cp.CANOPY_STRUTS[1]), cp.visor_strut(cp.VISOR_STRUTS[0])
    dx = cp.VISOR_STRUTS[1] - cp.VISOR_STRUTS[0]
    fwd = lambda s: s.translate(cq.Vector(dx, 0, 0))  # noqa: E731
    vis_copies = [("_rl", lambda s: s), ("_fl", fwd), ("_rr", kit.mirror_y), ("_fr", lambda s: fwd(kit.mirror_y(s)))]
    n_out = cp._out_n()
    P = {
        "flank": base.spec(flank, "white", "PETG", how="standing on its bottom edge", flat=_flat(flank, (0, 0, -1)), mirror=True,
                           spool="white PETG"),
        "rib_comb": base.spec(cp.rib_comb(), "orange", how="strip down", flat=_flat(cp.rib_comb(), (0, -1, 0)), fill=1.0, mirror=True),
        "canopy": base.spec(cp.tilt(canopy), "white", how="plate down", flat=_flat(canopy, (0, 0, -1)), t=cp.PLATE),
        "solar_panel": base.spec(cp.tilt(panel), "black", how="flat", flat=_flat(panel, (0, 0, -1)), t=1.2, spool="black PLA+"),
        "solar_grid": base.spec(cp.tilt(grid), "ice", how="flat", flat=_flat(grid, (0, 0, -1)), fill=1.0),
        "strut_rear": base.spec(s_rear, "black", "PETG", how="on end", flat=_flat(s_rear, (0, 0, -1)), fill=1.0, mirror=True),
        "strut_front": base.spec(s_front, "black", "PETG", how="on end", flat=_flat(s_front, (0, 0, -1)), fill=1.0, mirror=True),
        "strut_visor": base.spec(s_vis, "black", "PETG", how="on end", flat=_flat(s_vis, (0, 0, -1)), fill=1.0, copies=vis_copies),
        "visor": base.spec(visor, "white", how="top down", flat=_flat(visor, (0, 0, 1)), t=cp.PLATE),
        "collar": base.spec(cp.collar(), "orange", how="flat", flat=_flat(cp.collar(), (0, 0, -1)), fill=1.0),
        "pannier": base.spec(pannier, "white", how="outer face down", flat=_flat(pannier, n_out), t=cp.SKIN, mirror=True, door=True),
        "fascia": base.spec(fascia, "white", how="on its end", flat=_flat(fascia, (0, -1, 0)), t=ct.FASCIA_T),
        "tail": base.spec(tail, "black", "PETG", how="back face down", flat=_flat(tail, (-1, 0, 0)), t=2.4),
        "hub_cap": base.spec(cap, "orange", how="back face down", flat=_flat(cap, (0, -1, 0)), t=2.0, copies=base.wheel_copies()),
        "antenna": base.spec(ct.antenna(), "tpu", "TPU", how="lying on the leaf's flat", flat=_flat(ct.antenna(), (0, 1, 0)), fill=1.0),
        "antenna_tip": base.spec(ct.antenna_tip(), "red", "PETG", how="flat", flat=_flat(ct.antenna_tip(), (0, -1, 0)), fill=1.0),
        "sun_badge": base.spec(ct.sun_badge(-80.0, 15.0), "yellow", how="flat", flat=_flat(ct.sun_badge(-80.0, 15.0), tuple(-c for c in n_out)),
                               fill=1.0, mirror=True),
        "pannier_band": base.spec(ct.pannier_band(), "orange", how="flat", flat=_flat(ct.pannier_band(), tuple(-c for c in n_out)),
                                  fill=1.0, mirror=True),
        "pannier_tip": base.spec(ct.pannier_tip(), "red", "PETG", how="flat", flat=_flat(ct.pannier_tip(), (-1, -1, 0)), fill=1.0, mirror=True),
        "brim_strip": base.spec(ct.brim_strip(), "ice", how="flat", flat=_flat(ct.brim_strip(), (-1, 0, -1)), fill=1.0),
        "bumper": base.spec(ct.bumper(), "tpu", "TPU", how="face down", flat=_flat(ct.bumper(), (1, 0, 0)), fill=0.6),
        "bumper_hazard": base.spec(ct.bumper_hazard(1), "yellow", how="flat", flat=_flat(ct.bumper_hazard(1), (-1, 0, 0)), fill=1.0,
                                   mirror=True),
        "visor_sun": base.spec(ct.visor_sun(), "yellow", how="flat", flat=_flat(ct.visor_sun(), (0, 0, -1)), fill=1.0),
        "tail_hazard": base.spec(ct.tail_hazard(1), "yellow", how="flat", flat=_flat(ct.tail_hazard(1), (1, 0, 0)), fill=1.0, mirror=True),
        "tail_lamp": base.spec(ct.tail_lamp(1), "redlamp", "PETG", how="flat", flat=_flat(ct.tail_lamp(1), (1, 0, 0)), fill=1.0,
                               mirror=True, spool="red PETG"),
    }
    P.update(plates)
    for name, text, sy in TAGS:
        plate, letters, flat = ct.tag(text, 6.0, (112.0, sy * 45.0, 92.0), (1, 0, 0), (0, 1, 0))
        P[name] = base.spec(plate.fuse(letters).clean(), "black", how="face up; pause at 1.6 mm, orange letters", flat=flat,
                            fill=1.0, spool="black PLA+, orange from 1.6 mm", show=[("", plate, "black"), ("_letters", letters, "orange")])
    box, cav, spk = base.speaker_box(_voice_plane(), SPK["w"], SPK["h"], SPK["d"], port_on_box=False)
    P["voice_box"] = base.spec(box, "black", "PETG", how="far wall down", flat=_flat(box, (0, -1, 0)), t=1.6, option="voice")
    global _EX
    _EX = dict(cavity=cav, speaker=spk)
    return P


def _roof_seat(x, y):
    """(seat, out) of a button head on the canopy's top at (x, y)."""
    p = cp.tilt(cq.Vertex.makeVertex(x, y, 0.0)).Center()
    q = cp.tilt(cq.Vertex.makeVertex(x, y, 1.0)).Center()
    return p.toTuple(), (q - p).toTuple()


def hardware():
    hw = []
    for sy in (1, -1):
        s = "l" if sy > 0 else "r"
        x0 = cp.TAIL_X0
        hw += [base.screw(f"foot_{s}", "m3", 8, (45.0, sy * 35.0, cp.FLANK_Z0 + 2.4), (0, 0, 1)),
               base.screw(f"tail_block_{s}", "m3", 8, (x0, sy * 16.0, 114.0), (-1, 0, 0)),
               base.screw(f"tail_flank_{s}", "m3", 8, (x0, sy * 58.0, 146.0), (-1, 0, 0)),
               base.screw(f"tail_pannier_{s}", "m3", 8, (x0, sy * 80.0, 115.0), (-1, 0, 0)),
               base.screw(f"pannier_front_{s}", "m3", 20, (92.0, sy * 34.0, 122.4), (0, 0, 1)),
               base.screw(f"nose_{s}", "m3", 10, (93.0, sy * 47.0, 90.4), (0, 0, 1))]
        hw += [("ins_" + n, None, 0.35) for n in (f"foot_{s}", f"flank_end_{s}", f"pannier_rear_{s}")]
        for x in cp.CANOPY_STRUTS:
            seat, out = _roof_seat(x, sy * cp.STRUT_Y)
            hw.append(base.screw(f"canopy_{s}_{x:.0f}", "m3", 8, seat, out))
        for x in cp.VISOR_STRUTS:
            hw.append(base.screw(f"visor_{s}_{x:.0f}", "m3", 8, (x, sy * cp.STRUT_Y, cp.VISOR_Z), (0, 0, 1)))
        for x in cp.CANOPY_STRUTS + cp.VISOR_STRUTS:
            hw += [(f"stud_{s}_{x:.0f}", None, base.MASS_G["m3"](12)), (f"ins_pad_{s}_{x:.0f}", None, 0.35),
                   (f"ins_strut_lo_{s}_{x:.0f}", None, 0.35), (f"ins_strut_hi_{s}_{x:.0f}", None, 0.35)]
    pl = _plates()
    for key in ("name_plate_l", "name_plate_r", "model_plate"):
        hw += base.plate_screws(key, pl[key]["info"], pl[key]["loc"])
    caps = base.cap_screws("cap", 2.0)
    for suffix, fn in base.wheel_copies():
        hw += [(n + suffix, fn(h), g) for n, h, g in caps]
    hw.append(("loom", None, 4.0))
    return hw


def _side_gap():
    """Open side area between the flank's top and the roofs over the Jetson's length, less the struts."""
    x0, x1 = base.JET[0], base.JET[1]
    area, n = 0.0, 400
    struts = cp.CANOPY_STRUTS + cp.VISOR_STRUTS
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        if any(abs(x - sx) < cp.STRUT_R for sx in struts):
            continue
        top = cp.canopy_under(x) if x <= cp.CANOPY_X[1] - 2 else (cp.VISOR_Z - cp.PLATE if x >= cp.VISOR_X[0] else cp.VISOR_Z)
        area += (top - cp.FLANK_Z1) * (x1 - x0) / n
    return area


def extras():
    e = _EX
    module, _, eye, glass = base.oled(ct.eye_plane())
    refs = {"oled": module, "speaker": e["speaker"], "buzzer": base.buzzer_ref((cp.TAIL_X1, ct.BUZZER[0], ct.BUZZER[1]), (1, 0, 0)),
            "pam8403": base.pam_ref()}
    side = _side_gap()
    window = (min(base.JET[3], ct.TAIL_EAR[0]) - max(base.JET[2], -ct.TAIL_EAR[0])) * (base.JET[4] - 124.0)
    return dict(
        vents=dict(intake=[("left side, under the canopy", side)],
                   exhaust=[("right side, under the canopy", side), ("tail window", window)]),
        voice=dict(cavity=e["cavity"], port=base.PORT_D),
        refs=refs,
        allowed=[("loom", "sh_"), ("speaker", "voice_box"), ("antenna_tip", "antenna")],
        scene=[("eye", eye, "screen"), ("eye_glass", glass, "glass"), ("loom_l", ct.cable(1), "tpu"), ("loom_r", ct.cable(-1), "tpu")],
        notes=[f"side gap {side:.0f} mm2 each side", f"tail window {window:.0f} mm2", f"speaker box {e['cavity']:.1f} cm3",
               f"pannier lattice {cp.N_CELLS} cells"],
    )

