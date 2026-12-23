"""The step pictures of manual chapter E (docs/manual/img/e0.png to e10.png) as Blender jobs: what is already on the
robot pale, the parts of the step in colour and lifted off the way they go on, screws coloured by length as in the rest
of the manual (blue 8 mm, green 12 mm), a blue arrow along the way. Used by pictures.py."""
import fnmatch
import json
import math
import struct

BLUE = "#1F5FBF"
SCREW = {"8": "#2F7DE1", "12": "#2E9E4F"}
PALE = {"white": "#CFCDC8", "orange": "#D9B7A4", "black": "#8F8D89", "tpu": "#7E7C79", "dark": "#97958F", "red": "#CFA6A4", "steel": "#A7ABAF",
        "glass": "#6B6D70", "screen": "#A9C4CF"}

# step: stage of the CAD's parts (shell/parts.py STAGE), camera, [(patterns, lift mm)], [(arrow from, to)] in the robot frame, size
STEPS = {
    "e1": (1, dict(az=52, el=12), [("shell_hub_cap_l*", (0, 45, 0)), ("hw_m2_cap_?l*", (0, 75, 0)), ("shell_hub_cap_r*", (0, -45, 0)), ("hw_m2_cap_?r*", (0, -75, 0))],
           [((72, 143, 82), (72, 114, 82)), ((-72, 143, 82), (-72, 114, 82))]),
    "e2": (2, dict(az=32, el=24), [("shell_splitter", (75, 0, 0)), ("shell_nose_bars*", (92, 0, 0)), ("hw_nut_splitter*", (75, 0, 34)), ("hw_m3_splitter*", (0, 0, 42))],
           [((168, 0, 58), (120, 0, 58))]),
    "e3": (3, dict(az=30, el=20), [("shell_glacis", (62, 0, 26)), ("shell_glacis_slash*", (80, 0, 32)), ("shell_eye_bezel", (84, 0, 34)), ("eye_*", (62, 0, 26)),
                                   ("hw_ins_glacis*", (62, 0, 6)), ("hw_m3_glacis*", (0, 0, -30))], [((165, -58, 100), (118, -58, 80))]),
    "e4": (4, dict(az=146, el=16), [("shell_tail", (-55, 0, 0)), ("shell_tail_light*", (-75, 0, 0)), ("shell_diffuser", (-95, 0, -4)), ("hw_ins_hull_rear*", (-55, 0, 0)),
                                    ("hw_m3_tail*", (-85, 0, 0)), ("hw_m3_diffuser*", (-125, 0, 0)), ("hw_nut_diffuser*", (-40, 0, 0))],
           [((-150, 84, 100), (-106, 84, 100)), ((-150, -84, 100), (-106, -84, 100))]),
    "e6": (6, dict(az=38, el=20, fill=0.93), [("shell_hull", (0, 0, 70)), ("shell_hull_slash*", (0, 0, 70)), ("shell_tag*", (0, 0, 70)), ("hw_ins_visor*", (0, 0, 70)), ("hw_ins_collar*", (0, 0, 70)),
                                   ("hw_m3_hull_foot*", (0, 0, 125)), ("hw_m3_hull_rear*", (-35, 0, 0))], [((-20, 92, 205), (-20, 92, 150)), ((60, 92, 205), (60, 92, 150))]),
    "e7": (7, dict(az=38, el=22, fill=0.95), [("shell_visor", (0, 0, 55)), ("shell_brow*", (0, 0, 55)), ("shell_lamp*", (18, 0, 55)), ("shell_collar", (-25, 0, 45)), ("hw_m3_visor*", (0, 0, 90)),
                                   ("hw_m3_collar*", (-25, 0, 75))], [((104, 104, 228), (104, 104, 190)), ((104, -104, 228), (104, -104, 190))]),
    "e8": (8, dict(az=36, el=24), [("shell_wing_l", (0, 50, 40)), ("shell_wing_r", (0, -50, 40)), ("shell_wing_slash*_l", (0, 50, 40)), ("shell_wing_slash*_r", (0, -50, 40)),
                                   ("shell_wing_tip_l", (0, 50, 40)), ("shell_wing_tip_r", (0, -50, 40)), ("hw_ins_wing*l", (0, 50, 40)), ("hw_ins_wing*r", (0, -50, 40)),
                                   ("hw_m3_wing_front*", (0, 0, 24)), ("hw_m3_wing_rear*", (-35, 0, 0))], [((-10, 150, 130), (-10, 118, 104)), ((-10, -150, 130), (-10, -118, 104))]),
    "e9": (9, dict(az=58, el=12), [("shell_skirt_l", (0, 50, 0)), ("shell_skirt_r", (0, -50, 0)), ("hw_m2_skirt_l*", (0, 80, 0)), ("hw_m2_skirt_r*", (0, -80, 0))],
           [((-95, 164, 66), (-95, 124, 66)), ((0, 164, 48), (0, 124, 48))]),
    "e10": (10, dict(az=120, el=16), [("shell_mast", (0, 0, 40)), ("shell_mast_tip", (0, 0, 62)), ("shell_name_l*", (0, 40, 0)), ("shell_name_r*", (0, -40, 0)), ("hw_m2_name_l*", (0, 65, 0)),
                                      ("hw_m2_name_r*", (0, -65, 0)), ("shell_model*", (-45, 0, 0)), ("hw_m2_model*", (-70, 0, 0))], []),
}
# Glued on the bench with the part that carries them, although the CAD counts them to the last step.
WITH = {"e2": "shell_nose_bars*", "e3": "shell_glacis_slash* shell_eye* eye_*", "e4": "shell_tail_light*", "e6": "shell_hull_slash* shell_tag*",
        "e7": "shell_brow* shell_lamp*", "e8": "shell_wing_slash* shell_wing_tip*"}
VOICE = "shell_voice_box ref_voice* pcb_voice*"


def _hit(name, pats):
    return any(fnmatch.fnmatchcase(name, p) for p in pats.split())


def stages(meta):
    """{mesh: step number}, with the bench-glued parts moved to the step of their carrier."""
    out = {f[:-4]: s for f, s in meta.items()}
    for step, pats in WITH.items():
        out.update({n: STEPS[step][0] for n in out if _hit(n, pats)})
    return out


def arrow(path, a, b, r=1.5, n=20):
    """A round arrow from a to b as a binary STL (a cylinder and a cone)."""
    d = [y - x for x, y in zip(a, b)]
    L = math.sqrt(sum(v * v for v in d))
    u = [v / L for v in d]
    h = (0, 0, 1) if abs(u[2]) < 0.9 else (1, 0, 0)
    p = [u[1] * h[2] - u[2] * h[1], u[2] * h[0] - u[0] * h[2], u[0] * h[1] - u[1] * h[0]]
    m = math.sqrt(sum(v * v for v in p))
    p = [v / m for v in p]
    q = [u[1] * p[2] - u[2] * p[1], u[2] * p[0] - u[0] * p[2], u[0] * p[1] - u[1] * p[0]]

    def at(t, rad, i):
        c, s = math.cos(2 * math.pi * i / n) * rad, math.sin(2 * math.pi * i / n) * rad
        return [a[k] + u[k] * t + p[k] * c + q[k] * s for k in range(3)]
    neck, tris = L - 5 * r, []
    for i in range(n):
        rings = [at(0, 0.001, i), at(0, r, i), at(neck, r, i), at(neck, 2.5 * r, i), at(L, 0.001, i)]
        nxt = [at(0, 0.001, i + 1), at(0, r, i + 1), at(neck, r, i + 1), at(neck, 2.5 * r, i + 1), at(L, 0.001, i + 1)]
        for k in range(4):
            tris += [(rings[k], nxt[k], nxt[k + 1]), (rings[k], nxt[k + 1], rings[k + 1])]
    with open(path, "wb") as f:
        f.write(b" " * 80 + struct.pack("<I", len(tris)))
        for t in tris:
            f.write(struct.pack("<12fH", 0, 0, 0, *[c for v in t for c in v], 0))


def _colour(name, col, lengths):
    return SCREW.get(str(lengths.get(name)), col) if name.startswith("hw_m3") else col


def job(step, out, mesh, img, lengths):
    """Writes a mesh folder index for one step (the STLs are linked, not copied) and returns the Blender job."""
    index, st = json.loads((mesh / "index.json").read_text()), stages(json.loads((mesh / "stages.json").read_text()))
    num, cam, lifts, arrows = STEPS[step]
    d = out / step
    d.mkdir(parents=True, exist_ok=True)
    pick = {}
    for f, col in index.items():
        n = f[:-4]
        if st[n] > num or _hit(n, VOICE):
            continue
        at = [0, 0, 0]
        if st[n] == num:
            at = next((list(v) for p, v in lifts if _hit(n, p)), at)
            col = _colour(n, col, lengths)
        else:
            col = PALE.get(col, "#9A9893")
        pick[f] = dict(c=col, at=at)
        if not (d / f).exists():
            (d / f).symlink_to(mesh / f)
    for i, (a, b) in enumerate(arrows):
        arrow(d / f"arrow_{i}.stl", a, b)
        pick[f"arrow_{i}.stl"] = BLUE
    (d / "index.json").write_text(json.dumps(pick))
    return dict(robots=[dict(mesh=str(d))], samples=130, light=0.5, key=0.5, floor="#A5A29A", wall="#9A978F",
                shots=[dict(out=str(img / f"{step}.png"), size=[1500, 1100], **{"fill": 1.12, "lens": 70, **cam})])
