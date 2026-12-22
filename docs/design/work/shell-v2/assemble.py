"""Builds one stage C concept on the real frame, runs checks2 on it and writes, into a scratch folder,
report.json and one STL per component in place with index.json (file -> colour) for Blender.

    python assemble.py <concept module: concept_a | concept_b | concept_c> <out dir> [--no-mesh]
"""
import importlib
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import base  # noqa: E402  (sets the paths)
import checks2  # noqa: E402

FRAME_COLORS = [("chassis", "dark"), ("deck", "dark"), ("motor_mount", "dark"), ("lidar_tower", "dark"),
                ("astra_", "dark"), ("wheel", "black"), ("tyre", "tpu")]


def run(mod_name, out, mesh=True):
    t0 = time.time()
    out = pathlib.Path(out)
    (out / "mesh").mkdir(parents=True, exist_ok=True)
    concept = importlib.import_module(mod_name)
    base.frame()
    print(f"frame in {time.time() - t0:.0f} s", flush=True)
    P = concept.parts()
    hw = concept.hardware()
    ex = concept.extras()
    print(f"built in {time.time() - t0:.0f} s; checking", flush=True)
    res, problems = checks2.run(concept, P, hw, ex)
    rows = [dict(part=n, qty=sp["qty"], bed=res["beds"][n], grams=res["per"][n], spool=sp["spool"], how=sp["how"],
                 door=sp["door"], option=sp["option"]) for n, sp in P.items()]
    report = dict(concept=mod_name, title=concept.TITLE, line=concept.LINE, res=res, rows=rows, problems=problems,
                  screws=len(hw), notes=ex.get("notes", []))
    (out / "report.json").write_text(json.dumps(report, indent=1, default=str))
    print(f"checked in {time.time() - t0:.0f} s", flush=True)
    if mesh:
        export(out / "mesh", P, hw, ex)
    keys = ("tyre", "highest", "jetson", "vents", "shell", "budget", "options", "robot", "com", "tip", "drive", "cavity")
    print(json.dumps({k: res.get(k) for k in keys}, default=str))
    print("PROBLEMS:" if problems else "no problems", *problems, sep="\n  ")
    print(f"done in {time.time() - t0:.0f} s")


def export(mdir, P, hw, ex):
    from olivaw_parts import FINISHES, finish_of
    solids, bought, _, _ = base.frame()
    index = {}
    for f in mdir.glob("*.stl"):
        f.unlink()

    def put(name, shape, color, tol=0.05):
        if shape is None:
            return
        f = f"{name}.stl"
        shape.exportStl(str(mdir / f), tol, 0.2)
        index[f] = color
    for name, iname, _, fn in base.instances(P):
        pieces = P[name]["show"] or [("", P[name]["solid"], P[name]["color"])]
        for suffix, s, col in pieces:
            put(f"sh_{iname}{suffix}", fn(s), col)
    for n, s, _ in solids:
        put(n, s, next((c for pre, c in FRAME_COLORS if n.startswith(pre)), "dark"), 0.08)
    for n, b in bought.items():
        if b.part is None:
            put(n, b.shape, "black", 0.08)
            continue
        for leaf, s in b.part.subs:
            col = FINISHES.get(finish_of(leaf), ("#999999", "body"))[0]
            if leaf.startswith(("glass", "screen")) or "lens" in leaf:
                col = "glass"
            put(f"{n}__{leaf}".replace("/", "_").replace(".", "_"), s.moved(b.at), col, 0.08)
    for n, head, _ in hw:
        put(f"hw_{n}", head, "steel", 0.05)
    for n, s, col in ex.get("scene", []):
        put(f"sc_{n}", s, col)
    for n, s in ex.get("refs", {}).items():
        put(f"ref_{n}", s, "#2f5d3a" if "pam" in n else "black", 0.08)
    (mdir / "index.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], "--no-mesh" not in sys.argv)
