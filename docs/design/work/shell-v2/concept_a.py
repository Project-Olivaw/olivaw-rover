"""Concept A, EXPEDITION: an expedition crawler with a raised sensor head. A faceted hexagonal-section
carapace (two halves) over the Jetson, a hollow octagonal head that frames the lidar like a turret
collar and throws a brow with two lamp ears over the depth camera, sponson pods over the wheels with
fender lips (the battery doors), a TPU bumper, a chin with the OLED eye, an armoured hex hub cap on each
wheel, a hexagonal TPU whip with a red tip, a sleeved cable loop.
"""
import a_parts as ap
import a_trim as at
import base
import kit
from shell import marks

TITLE = "A  EXPEDITION"
LINE = ("Expedition crawler: faceted hexagonal carapace, an octagonal sensor head framing the lidar with a brow "
        "and lamp ears over the camera, sponson pods with fender lips, armoured hex hubs.")
NAME_AT = (-12.0, ap.POD_OUT, 103.8)
MODEL_AT = (ap.REAR_X, 0.0, 140.0)
SPK = dict(x=-82.0, z=139.0, w=38.0, h=26.0, d=25.0)
BUZZER = ap.BUZZER


def _voice_plane():
    y = ap.SIDE_Y - ap.SKIN - 0.5
    return kit.plane((SPK["x"], y, SPK["z"]), (0, -1, 0), (1, 0, 0))


def _plates():
    out = {}
    for which, at, xdir, n in (("name", NAME_AT, (-1, 0, 0), (0, 1, 0)), ("model", MODEL_AT, (0, -1, 0), (-1, 0, 0))):
        body, letters, info, loc = base.plate_at(which, at, xdir, n)
        b0, l0, _ = marks.name_plate() if which == "name" else marks.model_plate()
        out[f"{which}_plate"] = base.spec(body.fuse(letters).clean(), "white", how="face up; pause at 2.0 mm, orange letters",
                                          flat=b0.fuse(l0).clean(), t=2.0, mirror=(which == "name"), door=(which == "name"),
                                          spool="white PLA+, orange from 2.0 mm",
                                          show=[("", body, "white"), ("_letters", letters, "orange")])
        out[f"{which}_plate"]["info"], out[f"{which}_plate"]["loc"] = info, loc
    return out


def parts():
    rear, fore, crown_area, win, gills = ap.carapace()
    rear = rear.cut(kit.cyl((SPK["x"], ap.SIDE_Y - ap.SKIN - 1, SPK["z"]), (0, 1, 0), base.PORT_D, ap.SKIN + 0.6))
    fore = kit.union(fore, *ap.feet())
    for sy in (1, -1):
        fore = fore.cut(kit.cyl((ap.SPLIT_X + 3.5, sy * 70.0, 139.0), (0, -sy, 0), 2.4, 6.0))
    head = ap.sensor_head()
    pod, n_pod_cells = ap.pod()
    pod = pod.fuse(at.mast_socket()).clean()
    pod_stencil, _, _ = base.stencil("R-01", 8.5, kit.plane((66.0, ap.POD_OUT + 0.01, 104.0), (0, -1, 0), (-1, 0, 0)), 0.6)
    base.note_text("R-01", 8.5)
    pod = pod.cut(pod_stencil)
    tail, n_tail = ap.tail()
    nose = ap.nose()
    chin = at.chin()
    cap = at.hub_cap()
    P = {
        "carapace_rear": base.spec(rear, "white", how="crown down", flat=base.on_bed(rear, (0, 0, 1)), t=ap.SKIN),
        "carapace_fore": base.spec(fore, "white", how="crown down", flat=base.on_bed(fore, (0, 0, 1)), t=ap.SKIN),
        "sensor_head": base.spec(head, "white", how="top down", flat=base.on_bed(head, (0, 0, 1)), t=ap.SKIN),
        "pod": base.spec(pod, "white", how="outer face down", flat=base.on_bed(pod, (0, 1, 0)), t=ap.SKIN, mirror=True, door=True),
        "tail": base.spec(tail, "white", "PETG", how="back face down", flat=base.on_bed(tail, (-1, 0, 0)), t=2.4, spool="white PETG"),
        "nose": base.spec(nose, "tpu", "TPU", how="on its end, 3 walls, 10 % gyroid", flat=base.on_bed(nose, (0, -1, 0)), fill=0.5),
        "chin": base.spec(chin, "white", how="on its end", flat=base.on_bed(chin, (0, -1, 0)), t=at.CHIN_T),
        "hub_cap": base.spec(cap, "orange", how="back face down", flat=base.on_bed(cap, (0, -1, 0)), t=2.0, copies=base.wheel_copies()),
        "mast": base.spec(at.mast(), "tpu", "TPU", how="lying on a flat", flat=base.on_bed(at.mast(), (0, 1, 0)), fill=1.0),
        "mast_tip": base.spec(at.mast_tip(), "red", "PETG", how="small end down", flat=base.on_bed(at.mast_tip(), (0, 0, -1)), fill=1.0),
        "pod_stripe": base.spec(ap.pod_stripe(), "orange", how="back down", flat=base.on_bed(ap.pod_stripe(), (0, -1, -1)), fill=1.0, mirror=True),
        "head_band": base.spec(at.head_band(), "orange", how="on edge", flat=base.on_bed(at.head_band(), (0, 0, -1)), fill=1.0),
        "chin_fang": base.spec(at.chin_fangs().Solids()[0], "orange", how="back down",
                               flat=base.on_bed(at.chin_fangs().Solids()[0], (-1, 0, 0)), fill=1.0, mirror=True),
        "brow": base.spec(ap.brow(), "black", "PETG", how="top down", flat=base.on_bed(ap.brow(), (0, 0, 1)), t=ap.SKIN),
        "brow_strip": base.spec(at.brow_strip(), "ice", how="back down", flat=base.on_bed(at.brow_strip(), (-94, -11, -94)), fill=1.0),
        "brow_chevron": base.spec(at.brow_chevron(), "orange", how="flat", flat=base.on_bed(at.brow_chevron(), (0, 0, -1)), fill=1.0),
        "crown_band": base.spec(at.crown_band(), "orange", how="crown facet down", flat=base.on_bed(at.crown_band(), (0, 0, 1)), fill=1.0),
        "pod_tip": base.spec(at.pod_tip(), "red", "PETG", how="back down", flat=base.on_bed(at.pod_tip(), (-1, -1, 0)), fill=1.0, mirror=True),
        "lamp": base.spec(ap.lamp(1), "lamp", how="flat", flat=base.on_bed(ap.lamp(1), (-1, 0, 0)), fill=1.0, mirror=True,
                          spool="yellow matte PLA"),
        "tail_lamp": base.spec(ap.tail_lamp(1), "redlamp", "PETG", how="flat", flat=base.on_bed(ap.tail_lamp(1), (-1, 0, 0)),
                               fill=1.0, mirror=True, spool="red PETG"),
        "nose_hazard": base.spec(ap.nose_hazard(1), "yellow", how="flat", flat=base.on_bed(ap.nose_hazard(1), (-1, 0, 0)), fill=1.0, mirror=True),
        "tail_hazard": base.spec(ap.tail_hazard(1), "yellow", how="flat", flat=base.on_bed(ap.tail_hazard(1), (1, 0, 0)), fill=1.0, mirror=True),
    }
    P.update(_plates())
    for name, text, cap, where, side in (("tag_r01", "R-01", 8.0, (-62.0, ap.SIDE_Y, 138.0), 1), ("tag_p2", "P2", 11.0, (34.0, -ap.SIDE_Y, 138.0), -1)):
        plate, letters, flat = at.tag(text, cap, where, side)
        P[name] = base.spec(plate.fuse(letters).clean(), "black", how="face up; pause at 1.6 mm, orange letters", flat=flat,
                            fill=1.0, spool="black PLA+, orange from 1.6 mm", show=[("", plate, "black"), ("_letters", letters, "orange")])
    box, cav, spk = base.speaker_box(_voice_plane(), SPK["w"], SPK["h"], SPK["d"], port_on_box=False)
    P["voice_box"] = base.spec(box, "black", "PETG", how="far wall down", flat=base.on_bed(box, (0, -1, 0)), t=1.6,
                               option="voice")
    global _EX
    _EX = dict(crown=crown_area, window=win, gills=gills, cavity=cav, speaker=spk)
    return P


def hardware():
    from a_parts import REAR_X, SPLIT_X, TAIL_X0, TOP_Z, HEAD_TOP
    hw = []
    for sy in (1, -1):
        s = "l" if sy > 0 else "r"
        hw += [base.screw(f"tail_block_{s}", "m3", 8, (TAIL_X0, sy * 16.0, 114.0), (-1, 0, 0)),
               base.screw(f"pod_front_{s}", "m3", 20, (92.0, sy * 34.0, ap.POD_TOP - ap.SKIN + 0.2), (0, 0, 1)),
               base.screw(f"pod_rear_{s}", "m3", 10, (TAIL_X0, sy * 68.0, 117.0), (-1, 0, 0)),
               base.screw(f"foot_{s}", "m3", 8, (45.0, sy * 35.0, 127.6), (0, 0, 1)),
               base.screw(f"rear_wall_{s}", "m3", 8, (REAR_X, sy * 30.0, 130.0), (-1, 0, 0)),
               base.screw(f"splice_{s}", "m2", 6, (SPLIT_X + 3.5, sy * ap.SIDE_Y, 139.0), (0, sy, 0)),
               base.screw(f"chin_{s}", "m3", 10, (111.0, sy * 40.0, 62.4), (0, 0, 1), visible=False)]
        hw += [("ins_" + n, None, 0.35) for n in (f"pod_rear_{s}", f"foot_{s}", f"rear_wall_{s}", f"brow_{s}")]
        hw.append(base.screw(f"brow_{s}", "m3", 12, (68.0, sy * 56.0, 150.0), (0, 0, -1), visible=False))
        hw += [("nut_chin_" + s, None, 0.24)]
    hw += [base.screw(f"head_{i}", "m2", 8, (x, y, HEAD_TOP - 1.4), (0, 0, 1)) for i, (x, y) in enumerate(ap.head_screws(), 1)]
    for P_ in (_plates(),):
        for which in ("name", "model"):
            sp = P_[f"{which}_plate"]
            screws = base.plate_screws(f"{which}_plate", sp["info"], sp["loc"])
            hw += screws
            if which == "name":
                hw += [(n + "_r", kit.mirror_y(h), g) for n, h, g in screws]
    caps = base.cap_screws("cap", 2.0)
    for suffix, fn in base.wheel_copies():
        hw += [(n + suffix, fn(h), g) for n, h, g in caps]
    hw.append(("loom", None, 3.0))
    return hw


def extras():
    e = _EX
    pl = at.eye_plane()
    module, _, eye, glass = base.oled(pl)
    refs = {"oled": module, "speaker": e["speaker"], "buzzer": base.buzzer_ref((ap.TAIL_X1, BUZZER[0], BUZZER[1]), (1, 0, 0)),
            "pam8403": base.pam_ref()}
    return dict(
        vents=dict(intake=[("crown hex grille", e["crown"])],
                   exhaust=[("right connector window", e["window"]), ("left gills", e["gills"])]),
        voice=dict(cavity=e["cavity"], port=base.PORT_D),
        refs=refs,
        allowed=[("loom", "sh_"), ("speaker", "voice_box"), ("mast", "pod"), ("mast_tip", "mast")],
        scene=[("eye", eye, "screen"), ("eye_glass", glass, "glass"), ("loom", at.cable(), "tpu")],
        notes=[f"crown cells {e['crown']:.0f} mm2", f"speaker box {e['cavity']:.1f} cm3"],
    )
