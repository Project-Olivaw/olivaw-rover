"""The Vector shell on the real frame as one STL per visible component, in place, with index.json (file -> colour:
a key of render_blender.COLORS or a hex) and stages.json (file -> the step of manual chapter E that fits it, 0 for
the bare robot). Reads the production CAD (hardware/cad); writes nothing in hardware/.

    python meshes.py <out dir>
"""
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "hardware" / "cad"))

import build  # noqa: E402
import cadquery as cq  # noqa: E402
import refs  # noqa: E402
from olivaw_parts import FINISHES, finish_of  # noqa: E402
from shell import fasteners, parts, voice  # noqa: E402
from shell.hull import TAIL_X1  # noqa: E402

FRAME_COLORS = [("chassis", "dark"), ("deck", "dark"), ("motor_mount", "dark"), ("lidar_tower", "dark"),
                ("astra_", "dark"), ("wheel", "black"), ("tyre", "tpu")]


def fastener(f):
    """A screw (button or countersunk head and shank), a brass insert or a nut, with its colour key."""
    n, s, cyl = cq.Vector(*f["out"]), cq.Vector(*f["seat"]), cq.Solid.makeCylinder
    if f["kind"] == "m3":
        return cyl(2.85, 1.65, s, n).fuse(cyl(1.45, f["length"], s, -n)).cut(cyl(1.1, 2.0, s + n * 0.7, n)), "steel"
    if f["kind"] == "m2cs":
        h = cq.Solid.makeCone(1.0, 1.95, 0.95, s - n * 0.95, n).fuse(cyl(0.9, f["length"], s - n * 0.5, -n))
        return h.cut(cyl(0.65, 1.0, s - n * 0.6, n)), "steel"
    if f["kind"] == "insert":
        return cyl(2.1, 5.7, s, -n).cut(cyl(1.3, 6.0, s + n * 0.1, -n)), "#D9A514"
    return cq.Workplane(cq.Plane(s, normal=-n)).polygon(6, 6.2).circle(1.5).extrude(2.4).val(), "steel"


def main(out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    index, stages = {}, {}

    def put(name, shape, colour, stage, tol=0.05):
        f = f"{name}.stl".replace("/", "_")
        shape.exportStl(str(out / f), tol, 0.2)
        index[f], stages[f] = colour, stage
    for part, inst, loc in build.placed():
        col = next((c for pre, c in FRAME_COLORS if inst.startswith(pre)), "dark")
        put(inst, build.PRINTED[part][0].val().located(loc), col, 0, 0.08)
    for n, b in refs.bought().items():
        if b.part is None:
            put(n, b.shape, "black", 0, 0.08)
            continue
        for leaf, s in b.part.subs:
            col = FINISHES.get(finish_of(leaf), ("#999999", "body"))[0]
            if leaf.startswith(("glass", "screen")) or "lens" in leaf:
                col = "glass"
            put(f"{n}__{leaf}".replace(".", "_"), s.moved(b.at), col, 0, 0.08)
    P = parts.parts()
    for inst, s, colour in parts.drawn():
        stage = next(p.stage for n, p in sorted(P.items(), key=lambda kv: -len(kv[0])) if inst.startswith(f"shell_{n}"))
        put(inst, s, colour, stage)
    for f in fasteners.fasteners():
        shape, col = fastener(f)
        put(f"hw_{f['name']}", shape, col, f["stage"])
    e = parts.extras()["eye"]
    put("eye_glass", e["glass"], "glass", parts.STAGE["trim"])
    put("eye_screen", e["screen"], "screen", parts.STAGE["trim"])
    for n, s in voice.references(TAIL_X1).items():
        put(n, s, "#2f5d3a" if "pam" in n else "black", parts.STAGE["voice"], 0.08)
    (out / "index.json").write_text(json.dumps(index, indent=1))
    (out / "stages.json").write_text(json.dumps(stages, indent=1))
    print(f"{len(index)} meshes in {out}")


if __name__ == "__main__":
    main(sys.argv[1])
